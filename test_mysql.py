import mysql.connector
from getpass import getpass
c=mysql.connector.connect(host='localhost',user=input('MySQL user: ') or 'root',password=getpass(),database='cs430_team3')
cur=c.cursor(); cur.execute('SHOW TABLES'); print(*cur.fetchall(),sep='\n'); c.close()
