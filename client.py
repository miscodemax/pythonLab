import socket

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

HOST = "127.0.0.1"
PORT = 8080
try:
    client.connect((HOST, PORT))

    while True:

        message = input('ecris le message pour le serveur')

        if message == 'q':
            break

        client.sendall(message.encode('utf-8') + b'\n')

    response = client.recv(1024)

    buffer = response

    while b'\n' in buffer:
        message, buffer = buffer.split(b'\n', 1)

        print(f'server: {message.decode('utf-8')}')

except ConnectionError:
    print('connexion echoue!')

finally:
    client.close()