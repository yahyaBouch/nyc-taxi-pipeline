from s3_client import creer_client, nom_bucket

s3 = creer_client()
reponse = s3.list_objects_v2(Bucket=nom_bucket(), Prefix="raw/")

for objet in reponse.get("Contents", []):
    print(objet["Key"], objet["Size"])