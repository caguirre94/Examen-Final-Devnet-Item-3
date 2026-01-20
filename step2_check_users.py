
#!/usr/bin/env python3
# step2_cli.py
import argparse
from step1_core import init_db, create_user, get_user, list_users, verify_password

def cli():
    parser = argparse.ArgumentParser(description="Gestión de usuarios (SQLite + PBKDF2)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init-db", help="Inicializa la base de datos")

    p_add = sub.add_parser("add-user", help="Crea un usuario")
    p_add.add_argument("--username", required=True)
    p_add.add_argument("--password", required=True)

    p_chk = sub.add_parser("check-user", help="Valida usuario/contraseña")
    p_chk.add_argument("--username", required=True)
    p_chk.add_argument("--password", required=True)

    sub.add_parser("list-users", help="Lista usuarios")

    args = parser.parse_args()

    if args.cmd == "init-db":
        init_db()
        print("[OK] DB inicializada")

    elif args.cmd == "add-user":
        init_db()
        if get_user(args.username):
            print("[=] El usuario ya existe")
        else:
            create_user(args.username, args.password)
            print(f"[OK] Usuario creado: {args.username}")

    elif args.cmd == "check-user":
        init_db()
        row = get_user(args.username)
        if not row:
            print("[X] Usuario no encontrado")
        else:
            ok = verify_password(args.password, row["salt"], row["password_hash"])
            print("[OK] Credenciales válidas" if ok else "[X] Credenciales inválidas")

    elif args.cmd == "list-users":
        init_db()
        rows = list_users()
        if not rows:
            print("(sin usuarios)")
        else:
            for r in rows:
                print(f"#{r['id']:>3}  {r['username']:20s}  creado: {r['created_at']}")

if __name__ == "__main__":
    cli()
