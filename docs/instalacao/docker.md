# Instalação com Docker

Este é o procedimento principal de instalação do RuyFrotas. O projeto utiliza Docker Compose para executar a aplicação Django, o banco de dados PostgreSQL e o servidor Nginx.

## Pré-requisitos

- Git;
- Docker Engine ou Docker Desktop;
- Docker Compose disponível pelo comando `docker compose`.

## Obter o projeto

Clone o repositório e entre no diretório do projeto:

```bash
git clone https://github.com/Pedro-Vitorino/RuyFrotas.git
cd RuyFrotas
```

## Configurar as variáveis de ambiente

Crie o arquivo `.env` a partir do modelo fornecido:

```bash
cp .env.exemplo .env
```

No Windows PowerShell, a cópia pode ser feita com:

```powershell
Copy-Item .env.exemplo .env
```

Preencha as variáveis com valores próprios do ambiente:

| Variável | Finalidade |
|---|---|
| `DEBUG` | Ativa ou desativa o modo de depuração. Em produção, deve permanecer desativado. |
| `SECRET_KEY` | Chave secreta do Django. Utilize uma chave forte e exclusiva. |
| `ALLOWED_HOSTS` | Hosts ou endereços autorizados pelo Django. |
| `DB_ENGINE` | Define o mecanismo de banco de dados. Para Docker, utilize `postgresql`. |
| `DB_NAME` | Nome do banco PostgreSQL. |
| `DB_USER` | Usuário do PostgreSQL. |
| `DB_PASSWORD` | Senha do usuário do PostgreSQL. |

Não compartilhe o arquivo `.env`, não o envie ao repositório e não publique seus valores.

## Validar a configuração

Após configurar o arquivo `.env`, é possível verificar a configuração resultante do Docker Compose:

```bash
docker compose config
```

Esse comando permite identificar problemas na configuração dos serviços e das variáveis de ambiente.

**Atenção:** a saída pode apresentar valores das variáveis de ambiente. Não a compartilhe publicamente sem antes verificar e ocultar informações sensíveis.

## Iniciar os serviços

Com o arquivo `.env` configurado e a validação realizada, execute:

```bash
docker compose up -d --build
```

O Compose inicia os serviços de banco de dados, aplicação Django e Nginx. O serviço da aplicação aguarda a verificação de saúde do PostgreSQL antes de iniciar.

## Inicialização automática

Durante a inicialização do contêiner da aplicação, o script `entrypoint.sh` executa automaticamente:

```bash
python manage.py migrate --noinput
python manage.py collectstatic --noinput
```

Em seguida, inicia o Gunicorn, responsável por executar a aplicação Django.

O Nginx recebe as requisições HTTP na porta 80 e encaminha as requisições dinâmicas para a aplicação.

## Verificar os serviços

Para verificar o estado dos contêineres, execute:

```bash
docker compose ps
```

Para acompanhar os registros da aplicação:

```bash
docker compose logs -f web
```

Para acompanhar todos os serviços:

```bash
docker compose logs -f
```

## Criar o primeiro superadministrador

Após a inicialização dos serviços, crie a primeira conta administrativa pelo Django Shell, executado dentro do contêiner `web`:

```bash
docker compose exec web python manage.py shell
```

Em seguida, siga o procedimento descrito em [Primeiro superadministrador](primeiro-superadministrador.md).

## Acesso

Acesse o endereço IP ou domínio configurado para o servidor.

A configuração Nginx fornecida pelo projeto atende requisições HTTP na porta 80. HTTPS não está configurado diretamente nessa configuração e exige uma camada TLS adicional.

## Parar os serviços

Para parar e remover os contêineres e a rede criada pelo Compose, execute:

```bash
docker compose down
```

Esse comando mantém os volumes nomeados, preservando os dados persistentes.

**Atenção:** não utilize `docker compose down -v` sem compreender suas consequências, pois essa opção também remove os volumes persistentes, incluindo os dados do banco de dados.