from pathlib import Path
import secrets
p=Path(__file__).resolve().parents[1]/'.env'
if p.exists():raise SystemExit('.env already exists; not overwritten')
p.write_text(f'DB_PASSWORD={secrets.token_hex(24)}\nJWT_SECRET={secrets.token_hex(32)}\n');p.chmod(0o600);print('Created local .env')
