# Visão geral da arquitetura

O RuyFrotas é uma aplicação web desenvolvida com Django para apoiar a gestão da frota municipal de Ruy Barbosa, RN.

## Ambiente Docker

A composição de serviços contém:

- **db:** banco de dados PostgreSQL;
- **web:** aplicação Django executada por Gunicorn;
- **nginx:** servidor HTTP e proxy reverso, responsável também por servir arquivos estáticos e mídias persistentes.

O Docker Compose organiza os serviços em uma rede interna e utiliza volumes nomeados para persistência do banco, arquivos estáticos coletados e mídias.

O Gunicorn atua como servidor WSGI da aplicação Django, enquanto o Nginx recebe as requisições HTTP externas e encaminha as requisições dinâmicas para o serviço `web`.

Os dados do PostgreSQL são armazenados em volume nomeado, permitindo preservar o banco de dados mesmo quando os contêineres são removidos, desde que os volumes não sejam excluídos.

## Execução local

Na instalação local padrão, o Django utiliza SQLite. O servidor de desenvolvimento é iniciado com `python manage.py runserver`.

## Estrutura principal

| Caminho | Responsabilidade |
|---|---|
| `config/` | Configurações do projeto Django e configuração WSGI/URLs globais. |
| `RuyFrotas/` | Aplicação principal: modelos, formulários, views, URLs, administração e migrações. |
| `RuyFrotas/templates/` | Templates HTML da interface. |
| `RuyFrotas/static/` | Arquivos estáticos próprios e bibliotecas de interface. |
| `nginx/` | Configuração do Nginx no ambiente Docker. |
| `docs/` | Documentação técnica, manual e materiais do projeto. |
| `docker-compose.yml` | Definição dos serviços Docker. |
| `Dockerfile` | Construção da imagem da aplicação. |
| `entrypoint.sh` | Migrações, coleta de arquivos estáticos e inicialização do Gunicorn. |
| `requirements.txt` | Dependências principais. |
| `requirements-prod.txt` | Dependências adicionais de produção. |

## Componentes da interface

A interface utiliza AdminLTE 4 e Bootstrap 5.3.8, além de bibliotecas de apoio como OverlayScrollbars, Bootstrap Icons e ApexCharts.

## Limitações conhecidas

O módulo de viagens possui modelo e formulário, mas ainda não está disponível na interface.

Os elementos visuais de notificações presentes na interface são apenas ilustrativos. Não existe atualmente um mecanismo operacional de geração e entrega de notificações.

A recuperação de senha por e-mail possui telas, mas o envio de e-mails não está configurado.