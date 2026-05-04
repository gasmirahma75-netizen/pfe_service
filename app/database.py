import pymysql
import pymysql.cursors

def get_connection():
    try:
        connection = pymysql.connect(
            host='127.0.0.1',
            port=3308, 
            user='root',
            password='',
            database='contracts_ai', 
            cursorclass=pymysql.cursors.DictCursor,
            charset='utf8mb4'
        )
    except pymysql.MySQLError as e:
        print(f"❌ Erreur de connexion à MySQL : {e}")
        return None

# --- MISE À JOUR ICI : AJOUT DES DATES ---
def save_contract_to_db(nom, montant, score, direction, date_debut, date_fin):
    """Insère un contrat avec ses dates dans la base de données."""
    connection = get_connection()
    if connection is None:
        return False
        
    try:
        with connection.cursor() as cursor:
            # On ajoute date_debut et date_fin dans la requête SQL
            sql = """INSERT INTO contracts (nom, montant, score_risque, direction, date_debut, date_fin) 
                     VALUES (%s, %s, %s, %s, %s, %s)"""
            
            # On passe les 6 paramètres au lieu de 4
            cursor.execute(sql, (nom, montant, score, direction, date_debut, date_fin))
            
            connection.commit() 
            print(f"✅ Succès : {nom} enregistré avec dates.")
            return True
            
    except Exception as e:
        print(f"❌ Erreur lors de l'insertion : {e}")
        if connection:
            connection.rollback()
        return False
    finally:
        if connection:
            connection.close()

def get_all_contracts():
    """Récupère tous les contrats pour l'affichage du Dashboard."""
    connection = get_connection()
    if connection is None:
        return []
    
    try:
        with connection.cursor() as cursor:
            sql = "SELECT * FROM contracts ORDER BY created_at DESC"
            cursor.execute(sql)
            return cursor.fetchall()
    except Exception as e:
        print(f"❌ Erreur lors de la lecture : {e}")
        return []
    finally:
        if connection:
            connection.close()