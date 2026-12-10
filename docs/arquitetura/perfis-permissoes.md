# Perfis e permissões

O sistema diferencia três perfis de utilização.

## Superadministrador

É um usuário com `tipo='ADMIN'` e `pode_gerenciar_administradores=True`.

Pode:
- acessar os módulos administrativos;
- consultar a lista de administradores;
- cadastrar administradores comuns ou outros superadministradores;
- definir, durante o cadastro, se o novo administrador poderá gerenciar administradores.

A interface atual não oferece edição ou exclusão de administradores.

## Administrador comum

É um usuário com `tipo='ADMIN'` e `pode_gerenciar_administradores=False`.

Pode cadastrar, consultar, editar e excluir registros nos módulos:
- veículos;
- motoristas;
- rotas;
- solicitações;
- manutenções;
- gastos.

Não possui acesso ao gerenciamento de administradores.

## Motorista

É um usuário com `tipo='MOTORISTA'`.

Pode:
- acessar o painel;
- acessar sua conta;
- cadastrar solicitações;
- consultar e acompanhar as próprias solicitações.

O motorista não administra os módulos de gestão da frota.


## Observação sobre as permissões

Os perfis e as permissões descritos nesta página pertencem à lógica de autorização do RuyFrotas. A distinção entre administrador comum e superadministrador é realizada pelo campo `pode_gerenciar_administradores`, e não pelos campos `is_staff` ou `is_superuser` do Django.