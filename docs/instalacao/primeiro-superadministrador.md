# Criação do primeiro superadministrador

O primeiro usuário administrativo deve ser criado manualmente pelo Django Shell. Essa conta precisa ser um **superadministrador do RuyFrotas**, pois é ela que poderá cadastrar e consultar os demais administradores.

## Abrir o Django Shell

Com Docker:

```bash
docker compose exec web python manage.py shell
```

Na instalação local:

```bash
python manage.py shell
```

## Criar a conta


Antes de criar a conta, verifique se o nome de usuário escolhido já existe:


No shell, execute:

```python
from django.contrib.auth import get_user_model

Usuario = get_user_model()

Usuario.objects.filter(username="admin").exists()

usuario = Usuario.objects.create_user(
    username="admin",
    email="admin@exemplo.com",
    password="SUBSTITUA-POR-UMA-SENHA-FORTE",
    tipo="ADMIN",
    pode_gerenciar_administradores=True,
)
```

Substitua o nome de usuário, e-mail e senha pelos valores definidos para a instalação. Não reutilize a senha do exemplo.

## Conferir a conta

```python
usuario.refresh_from_db()

print(usuario.username)
print(usuario.tipo)
print(usuario.pode_gerenciar_administradores)
print(usuario.is_staff)
print(usuario.is_superuser)
```

O resultado esperado para os campos da aplicação é:

- `tipo`: `ADMIN`;
- `pode_gerenciar_administradores`: `True`.

Os campos `is_staff` e `is_superuser` do Django não são o critério utilizado pelo RuyFrotas para identificar o superadministrador da aplicação. A permissão especial é controlada por `pode_gerenciar_administradores`.

Saia do shell:

```python
exit()
```

## Diferença entre superadministrador da aplicação e superusuário Django

No RuyFrotas, “superadministrador” é uma função da própria aplicação. O usuário é identificado por `tipo='ADMIN'` e recebe a permissão especial quando `pode_gerenciar_administradores=True`.

Isso não deve ser confundido com o superusuário do painel administrativo nativo do Django (`is_superuser=True`). A conta inicial do RuyFrotas não precisa receber essa permissão do Django.
