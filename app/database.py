import pymysql
import pymysql.cursors

def get_connection():
    try:
        connection = pymysql.connect(
            host='127.0.0.1',
            port=3308,  # <--- AJOUTE ÇA
            user='root',
            password='',
            database='contracts_ai', # <--- METS LE MÊME NOM QUE DANS INDEX.JS
            cursorclass=pymysql.cursors.DictCursor,
            charset='utf8mb4'
        )
    except pymysql.MySQLError as e:
        print(f"❌ Erreur de connexion à MySQL : {e}")
        return None

def save_contract_to_db(nom, montant, score, direction):
    """Insère un nouveau contrat analysé dans la base de données."""
    connection = get_connection()
    if connection is None:
        return False
        
    try:
        with connection.cursor() as cursor:
            # Requête SQL d'insertion
            sql = """INSERT INTO contracts (nom, montant, score_risque, direction) 
                     VALUES (%s, %s, %s, %s)"""
            
            # Exécution avec les paramètres
            cursor.execute(sql, (nom, montant, score, direction))
            
            # CRUCIAL : Valider l'enregistrement dans la base
            connection.commit() 
            print(f"✅ Succès : {nom} a été enregistré en base de données.")
            return True
            
    except Exception as e:
        print(f"❌ Erreur lors de l'insertion : {e}")
        connection.rollback() # Annule en cas d'erreur
        return False
    finally:
        connection.close()

def get_all_contracts():
    """Récupère tous les contrats pour l'affichage du Dashboard."""
    connection = get_connection()
    if connection is None:
        return []
    
    try:
        with connection.cursor() as cursor:
            # On trie par date décroissante pour avoir le plus récent en haut
            sql = "SELECT * FROM contracts ORDER BY created_at DESC"
            cursor.execute(sql)
            return cursor.fetchall()
    except Exception as e:
        print(f"❌ Erreur lors de la lecture : {e}")
        return []
    finally:
        connection.close()