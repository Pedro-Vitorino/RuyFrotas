# Manual do superadministrador

## Quem é o superadministrador?

O superadministrador é um administrador do RuyFrotas que possui a permissão especial de gerenciar outros administradores.

Essa permissão é controlada pelo campo `pode_gerenciar_administradores` e não deve ser confundida com os atributos `is_staff` e `is_superuser` do sistema de autenticação nativo do Django.

## Acessar administradores

1. Entre no RuyFrotas com sua conta de superadministrador.
2. No menu lateral, selecione **Administradores**.
3. Consulte a relação de administradores cadastrados.

A listagem apresenta os administradores comuns e os superadministradores cadastrados no sistema.

## Cadastrar administrador

1. Acesse **Administradores**.
2. Selecione a opção de cadastro.
3. Informe o nome de usuário, o e-mail e a senha.
4. Confirme a senha.
5. Defina se a nova conta poderá gerenciar administradores.
6. Confirme o cadastro.

Se a permissão de gerenciamento for concedida, a conta será um superadministrador do RuyFrotas. Caso contrário, será um administrador comum.

## Limitações da interface

Atualmente, a interface permite consultar e cadastrar administradores.

Não estão disponíveis operações de edição ou exclusão de administradores pela aplicação.