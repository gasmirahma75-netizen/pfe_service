import mysql.connector

def try_connect(port, pwd):
    try:
        conn = mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password=pwd,
            port=port,
            database="pfe-poste"
        )
        print(f"✅ SUCCÈS sur le port {port} avec mot de passe '{pwd}'")
        conn.close()
        return True
    except Exception as e:
        print(f"❌ ÉCHEC sur le port {port} avec mot de passe '{pwd}': {e}")
        return False

print("--- Phase de Diagnostic ---")
# Test Port 3306 (Port par défaut)
if not try_connect(3306, ""):
    try_connect(3306, "root")

# Test Port 3308 (Port alternatif WAMP)
if not try_connect(3308, ""):
    try_connect(3308, "root")