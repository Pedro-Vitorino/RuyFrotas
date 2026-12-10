# RuyFrotas

Sistema web para gerenciamento da frota municipal de Ruy Barbosa, Rio Grande do Norte.

O RuyFrotas reúne funcionalidades de gestão de veículos, motoristas, rotas, solicitações, manutenções e gastos. O sistema possui perfis de acesso distintos para administradores e motoristas.

## Tecnologias

- Python e Django 5.2
- PostgreSQL no ambiente Docker
- SQLite na instalação local padrão
- Docker Compose
- Nginx e Gunicorn no ambiente conteinerizado
- AdminLTE 4 e Bootstrap 5 para a interface

## Instalação

A implantação principal utiliza Docker Compose. Também é possível executar o projeto localmente com Python.

Consulte a documentação:

- [Documentação técnica](docs/index.md)
- [Instalação com Docker](docs/instalacao/docker.md)
- [Instalação local](docs/instalacao/local.md)
- [Manual do usuário](docs/manual/index.md)

## Primeiro acesso

Após a instalação e aplicação das migrações, o primeiro administrador deve ser criado pelo Django Shell. Essa primeira conta deve ser um **superadministrador do RuyFrotas**, com `tipo='ADMIN'` e `pode_gerenciar_administradores=True`.

Essa classificação é própria da aplicação e não equivale a conceder `is_staff=True` ou `is_superuser=True` no painel administrativo nativo do Django.

Veja [Criação do primeiro superadministrador](docs/instalacao/primeiro-superadministrador.md).

## Perfis

- **Superadministrador:** administra os usuários administradores, podendo consultar e cadastrar administradores comuns ou superadministradores.
- **Administrador comum:** gerencia veículos, motoristas, rotas, solicitações, manutenções e gastos.
- **Motorista:** cadastra solicitações e acompanha as próprias solicitações.

## Funcionalidades ainda não disponíveis

Os itens abaixo não devem ser considerados recursos operacionais na versão atual:

- Módulo de viagens: existe estrutura inicial no código, mas ainda não está disponível na interface.
- Notificações: ainda não implementadas.
- Recuperação de senha por e-mail: as telas existem, mas o envio de e-mails não está configurado.

## Documentação

A documentação técnica e o manual do usuário estão em `docs/`. A publicação como site está prevista por meio do MkDocs Material e GitHub Pages; a configuração de publicação deve ser concluída e testada antes de divulgar o endereço do site.

## Equipe

- Pedro Emanuel Vitorino Dias Monteiro
- Nicolly Silva Gomes de Lima
