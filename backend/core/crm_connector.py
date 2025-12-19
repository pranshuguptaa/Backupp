"""
CRM Connector - Syncs invoice data to Odoo CRM
"""

import sys
from pathlib import Path

# Add project root to Python path for direct execution
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import logging
import odoorpc
from typing import Dict, Optional, List
import json

from config.settings import CRM_CONFIG

logger = logging.getLogger(__name__)


class CRMConnector:
    """
    Connects to Odoo CRM and syncs invoice data
    """
    
    def __init__(self):
        """Initialize CRM connector"""
        self.odoo = None
        self.connected = False
        
        if not CRM_CONFIG["enabled"]:
            logger.info("CRM sync is disabled")
            return
        
        try:
            logger.info(f"Connecting to Odoo at {CRM_CONFIG['host']}:{CRM_CONFIG['port']}...")
            self.odoo = odoorpc.ODOO(CRM_CONFIG['host'], port=CRM_CONFIG['port'])
            self.odoo.login(
                CRM_CONFIG['database'],
                CRM_CONFIG['username'],
                CRM_CONFIG['password']
            )
            self.connected = True
            logger.info(f"✓ Connected to Odoo {self.odoo.version}")
        except Exception as e:
            logger.error(f"Failed to connect to CRM: {e}")
            self.connected = False
    
    def _format_invoice_note(self, invoice_data: Dict) -> str:
        """Format invoice data as readable note"""
        from datetime import datetime
        
        # Extract from nested structure
        invoice_info = invoice_data.get('invoice_info', {})
        vendor_details = invoice_data.get('vendor_details', {})
        financials = invoice_data.get('financials', {})
        company_details = invoice_data.get('company_details', {})
        
        order_no = invoice_info.get('order_no', 'N/A')
        invoice_date = invoice_info.get('invoice_date', 'N/A')
        total_bill = financials.get('total_bill', 0)
        
        note = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📄 INVOICE: {order_no}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Company: {company_details.get('company_name', 'N/A')}
Date: {invoice_date}
Time: {invoice_info.get('invoice_time', 'N/A')}
Total: ₹{total_bill}
Payment: {financials.get('mode_of_payment', 'N/A')}
Synced: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        # Add tax breakdown
        tax_details = financials.get('tax_details', {})
        if any(tax_details.values()):
            note += "\nTax Breakdown:\n"
            if tax_details.get('gst'):
                note += f"  GST: ₹{tax_details['gst']}\n"
            if tax_details.get('cgst'):
                note += f"  CGST: ₹{tax_details['cgst']}\n"
            if tax_details.get('sgst'):
                note += f"  SGST: ₹{tax_details['sgst']}\n"
            if tax_details.get('igst'):
                note += f"  IGST: ₹{tax_details['igst']}\n"
            if tax_details.get('ugst'):
                note += f"  UGST: ₹{tax_details['ugst']}\n"
        
        # Add line items
        line_items = invoice_data.get('line_items', [])
        if line_items:
            note += "\nLine Items:\n"
            for idx, item in enumerate(line_items, 1):
                product = item.get('product_name', 'Item')
                qty = item.get('quantity', 1)
                total = item.get('total_value', 0)
                note += f"  {idx}. {product} - Qty: {qty}, Total: ₹{total}\n"
        
        note += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        return note
    
    def sync_invoice(self, invoice_data: Dict) -> Optional[int]:
        """
        Sync invoice to CRM
        
        Args:
            invoice_data: Structured invoice data (new nested format)
            
        Returns:
            Partner ID if successful
        """
        if not self.connected:
            logger.warning("CRM not connected, skipping sync")
            return None
        
        try:
            Partner = self.odoo.env['res.partner']
            
            # Extract from nested structure
            vendor_details = invoice_data.get('vendor_details', {})
            buyer_details = invoice_data.get('buyer_details', {})
            invoice_info = invoice_data.get('invoice_info', {})
            
            # Determine if this is a buyer (customer) or vendor invoice
            # If buyer has a name, create customer contact; otherwise use vendor
            buyer_name = (buyer_details.get('buyer_name') or '').strip()
            vendor_name = (vendor_details.get('vendor_name') or '').strip()
            
            if buyer_name and buyer_name not in ['null', 'None', '']:
                # This is a sales invoice - create customer contact
                contact_name = buyer_name
                phone = None
                email = None
                address = buyer_details.get('buyer_address') or ''
                gst_vat = buyer_details.get('buyer_gst') or None
                is_company = False
            else:
                # This is a purchase invoice - create vendor contact
                contact_name = vendor_name or 'Unknown Vendor'
                phone = (vendor_details.get('phone_no') or '').strip() or None
                email = (vendor_details.get('email') or '').strip() or None
                address = vendor_details.get('vendor_address') or ''
                gst_vat = vendor_details.get('vendor_gst') or None
                is_company = True
            
            # Clean up GST/VAT (remove "NONE" strings)
            if gst_vat in ['NONE', 'null', 'None', '']:
                gst_vat = None
            
            order_no = invoice_info.get('order_no', 'N/A')
            
            # Search for existing partner
            domain = [('name', '=', contact_name)]
            partner_ids = Partner.search(domain, limit=1)
            
            # Prepare invoice note
            invoice_note = self._format_invoice_note(invoice_data)
            
            if partner_ids:
                # Update existing partner with invoice
                partner_id = partner_ids[0]
                partner = Partner.browse(partner_id)
                existing_comment = partner.comment or ''
                updated_comment = f"{existing_comment}\n\n{invoice_note}".strip()
                
                # Update fields if they're currently empty
                update_vals = {'comment': updated_comment}
                if not partner.street and address:
                    update_vals['street'] = address
                if not partner.vat and gst_vat:
                    update_vals['vat'] = gst_vat
                if not partner.phone and phone:
                    update_vals['phone'] = phone
                if not partner.email and email:
                    update_vals['email'] = email
                
                Partner.write([partner_id], update_vals)
                logger.info(f"✓ Updated partner {partner_id} with invoice {order_no}")
            else:
                # Create new partner with all available information
                partner_vals = {
                    'name': contact_name,
                    'is_company': is_company,
                    'comment': invoice_note
                }
                
                # Add optional fields if available
                if address:
                    partner_vals['street'] = address
                if gst_vat:
                    partner_vals['vat'] = gst_vat
                if phone:
                    partner_vals['phone'] = phone
                if email:
                    partner_vals['email'] = email
                
                # Add invoice reference as internal note
                partner_vals['comment'] = invoice_note
                
                partner_id = Partner.create(partner_vals)
                logger.info(f"✓ Created partner {partner_id} ({contact_name})")
            
            return partner_id
        
        except Exception as e:
            logger.error(f"Error syncing to CRM: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None
    
    def sync_json_file(self, json_path: Path) -> Dict:
        """
        Sync invoice from JSON file
        
        Args:
            json_path: Path to invoice JSON
            
        Returns:
            Result dictionary
        """
        try:
            with open(json_path, 'r') as f:
                invoice_data = json.load(f)
            
            partner_id = self.sync_invoice(invoice_data)
            
            # Get order_no from nested structure
            invoice_info = invoice_data.get('invoice_info', {})
            order_no = invoice_info.get('order_no', 'Unknown')
            
            if partner_id:
                return {
                    'success': True,
                    'order_no': order_no,
                    'partner_id': partner_id
                }
            else:
                return {
                    'success': False,
                    'order_no': order_no,
                    'error': 'Failed to sync'
                }
        
        except Exception as e:
            logger.error(f"Error processing {json_path}: {e}")
            return {'success': False, 'error': str(e)}
    
    def batch_sync(self, json_dir: Path) -> dict:
        """
        Sync all JSON files in directory
        
        Args:
            json_dir: Directory containing JSON files
            
        Returns:
            Sync results
        """
        if not self.connected:
            logger.warning("CRM not connected, skipping batch sync")
            return {"total": 0, "successful": 0, "failed": 0}
        
        json_files = list(json_dir.glob("*.json"))
        
        if not json_files:
            logger.warning(f"No JSON files found in {json_dir}")
            return {"total": 0, "successful": 0, "failed": 0}
        
        logger.info(f"Syncing {len(json_files)} invoices to CRM...")
        
        results = {"total": len(json_files), "successful": 0, "failed": 0, "details": []}
        
        for json_path in json_files:
            result = self.sync_json_file(json_path)
            
            if result.get('success'):
                results["successful"] += 1
            else:
                results["failed"] += 1
            
            results["details"].append({
                "file": json_path.name,
                "result": result
            })
        
        logger.info(f"Batch sync complete: {results['successful']}/{results['total']} successful")
        return results


# CLI usage
if __name__ == "__main__":
    import sys
    from config.settings import JSON_OUTPUT_DIR
    
    crm = CRMConnector()
    
    if not crm.connected:
        print("❌ Cannot connect to CRM")
        print("Make sure Odoo is running: docker-compose up -d")
        sys.exit(1)
    
    if len(sys.argv) > 1:
        # Sync specific file
        json_path = Path(sys.argv[1])
        result = crm.sync_json_file(json_path)
        print(f"Result: {result}")
    else:
        # Batch sync
        results = crm.batch_sync(JSON_OUTPUT_DIR)
        print(f"\nSynced: {results['successful']}/{results['total']} invoices")
