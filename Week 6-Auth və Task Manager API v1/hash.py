import bcrypt

password = "123456".encode("utf-8")

hashed = bcrypt.hashpw(password, bcrypt.gensalt())

print(hashed.decode())

# Login zamanı
entered_password = "123456".encode("utf-8")

if bcrypt.checkpw(entered_password, hashed):
    print("Password is correct!")
else:
    print("Wrong password!")