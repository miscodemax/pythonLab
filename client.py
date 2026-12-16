import socket
import threading
from datetime import datetime

def receive_message(client):
    try:
        buffer = b''
        while True:
            data = client.recv(1024)

            if not data:
                print('serveur actuellement fermee!')
                break

            buffer += data

            while b'\n' in buffer:
                message, buffer = buffer.split(b'\n', 1)
                now = datetime.now()
                print('\n' + message.decode('utf-8'))
                print(f'recus a {now.strftime('%H:%M (%A %d %B %Y)')}')

    except OSError as e:
        print(e)
    finally:
        client.close()

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

HOST = "192.168.1.32"
PORT = 8080
try:
    pseudo = input('Donne ton pseudo avant de te connecter: ')
    client.connect((HOST, PORT))
    print(f'connexion au serveur reussie!, bienvenue {pseudo}')

    thread = threading.Thread(
        target = receive_message,
        args = (client,),
        daemon = True
    )

    thread.start()

    while True:

        message = input(f'{pseudo} : ')


        if message == 'q':
            break

        client.sendall(pseudo.encode('utf-8') + b' : ' + message.encode('utf-8') + b'\n')

    

except ConnectionError as e:
    print('connexion echoue: {e}')

finally:
    client.close()

