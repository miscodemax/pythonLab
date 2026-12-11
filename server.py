import socket
import threading

active_client = set()
client_lock = threading.lock()

def handle_connect(conn, addr):
    print(f'connexion a {addr} etablie avec succes!')

    try:
        with conn:
            buffer = b''
            while True:

                data = conn.recv(1024)

                if not data:
                    break

                buffer += data

                while b'\n' in buffer:
                    message, buffer = buffer.split(b'\n', 1)

                    print(f'client {addr}: {message.decode('utf-8')}')

                response = f'reponse du server au message du client {addr[0]}:{addr[1]} {data.decode('utf-8')}'
                conn.sendall(response.encode('utf-8'))

    except OSError as e:
        print(e)

    finally:
        with client_lock:
            active_client.discard(threading.current_thread())

        print(f'le serveur {addr[0]}:{addr[1]} est deconnecte')

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)



HOST = "127.0.0.1"
PORT = 8080
first_client = False
try:
    server.bind((HOST, PORT))

    server.listen()

    server.settimeout(1.0)

    print(f"serveur en ecoute sur le port {HOST}:{PORT}")


    while True:
        try:
            conn, addr = server.accept()
        except socket.timeout:
            with client_lock:
                no_client = len(active_client) == 0

                if first_client and no_client:
                    print('plus aucune connexion disponible, serveur fermee!')
                    break

            continue
        thread = threading.Thread(
            target = handle_connect,
            args = (conn, addr),
            daemon=True
        )

        thread.start()
        first_client = True

        with client_lock:
            active_client.add(thread)

except KeyboardInterrupt:
    print('\nconnexion interrompue')

finally:
    server.close()
    print('serveur ferme')