from neo4j import GraphDatabase
import sys

sys.stdout.reconfigure(encoding='utf-8')

creds = [
    ('c8f9f820 (Professional)', 'neo4j+s://c8f9f820.databases.neo4j.io', 'neo4j', 'J4wukyJ-HAXoTvja8x6hpSm9RmgkvX1dz7lFWwyApR0'),
    ('08029be7 (Free)', 'neo4j+s://08029be7.databases.neo4j.io', '08029be7', '9kqx_kso4fhOQjEgjXRXFMMqI6SzfdW6if3_6NPstwE')
]

for name, uri, user, pwd in creds:
    print(f"Checking {name}...")
    try:
        driver = GraphDatabase.driver(uri, auth=(user, pwd))
        with driver.session() as session:
            n_count = session.run('MATCH (n) RETURN count(n) AS c').single()['c']
            r_count = session.run('MATCH ()-[r]->() RETURN count(r) AS c').single()['c']
            labels = session.run('CALL db.labels() YIELD label RETURN label').data()
            lbl_list = [l['label'] for l in labels]
            print(f"SUCCESS {name}: {n_count} nodes, {r_count} relationships.")
            print(f"Labels: {lbl_list}")
            # breakdown by label
            for l in lbl_list:
                c = session.run(f'MATCH (n:`{l}`) RETURN count(n) AS c').single()['c']
                print(f"  - :{l}: {c} nodes")
        driver.close()
    except Exception as e:
        print(f"ERROR {name}: {e}")

