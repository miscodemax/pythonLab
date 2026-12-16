import subprocess

cible = input('donne une adresse ip ou un nom de domaine: ')

commande = subprocess.run(['ping', cible], capture_output=True, timeout=5, text=True, encoding='cp850')



if commande.returncode == 0:
    print(f'{cible} est bien en ligne!')
    phrases = commande.stdout.splitlines()
    response = phrases[2:6]
else:
    print(f'commande echoue: {commande.stderr}')