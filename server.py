import socket
import threading

active_client = set()
client_lock = threading.Lock()

def broadcast(message, conn):

    with client_lock:
        recipient = list(active_client)

    for client in recipient:

        if client == conn:
            continue
        try:
            client.sendall(message)
        except OSError:
            pass

def handle_connect(conn, addr):
    print(f'connexion a {addr[0]}:{addr[1]} etablie avec succes!')
    
    try:
        with conn:
            with client_lock:
                    active_client.add(conn)

            buffer = b''
            while True:

                data = conn.recv(1024)

                if not data:
                    break

                buffer += data

                while b'\n' in buffer:
                    message, buffer = buffer.split(b'\n', 1)

                    print(f'{message.decode('utf-8')}')

                    response = f'{message.decode('utf-8')}\n'
                    broadcast(response.encode('utf-8'), conn)

    except OSError as e:
        print(e)
    finally:
        with client_lock:
            active_client.discard(conn)
        print(f"Deconnexion de {addr[0]}:{addr[1]}!")


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)



HOST = "0.0.0.0"
PORT = 8080

try:
    server.bind((HOST, PORT))

    server.listen()


    print(f"serveur en ecoute sur le port {HOST}:{PORT}")


    while True:
        
        conn, addr = server.accept()

       
        thread = threading.Thread(
            target = handle_connect,
            args = (conn, addr),
            daemon=True
        )

        thread.start()




except KeyboardInterrupt:
    print('\nconnexion interrompue')

finally:
    server.close()
    print('serveur ferme')