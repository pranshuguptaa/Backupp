
import psycopg2

# Database Credentials
DB_PARAMS = {
    "host": "localhost",
    "database": "postgres",
    "user": "postgres",
    "password": "payas@2000"
}

def view_data():
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        cur = conn.cursor()
        
        cur.execute("SELECT id, file_path, score FROM json_confidence_scores ORDER BY id ASC;")
        rows = cur.fetchall()
        
        print(f"{'ID':<5} | {'Score':<10} | {'File Path'}")
        print("-" * 100)
        
        for row in rows:
            print(f"{row[0]:<5} | {row[2]:<10} | {row[1]}")
            
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    view_data()
