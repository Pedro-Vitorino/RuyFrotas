# Instalação local

A execução local é uma alternativa para desenvolvimento e testes. Na configuração padrão, o projeto utiliza SQLite quando a variável `DB_ENGINE` não está definida como `postgresql`.

## Pré-requisitos

- Git;
- Python compatível com as dependências do projeto;
- pip.

A imagem Docker utiliza Python 3.14. Para manter o ambiente local alinhado ao ambiente conteinerizado, recomenda-se utilizar a mesma versão, quando disponível.

## Obter o projeto

```bash
git clone https://github.com/Pedro-Vitorino/RuyFrotas.git
cd RuyFrotas
```

## Criar e ativar o ambiente virtual

**Windows PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Caso a ativação seja bloqueada pela política de execução do PowerShell, consulte as orientações oficiais do Python e do Windows para ativação de ambientes virtuais.

**Linux ou macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

## Instalar dependências

Com o ambiente virtual ativado, execute:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

O arquivo `requirements.txt` contém as dependências principais da aplicação. O arquivo `requirements-prod.txt` acrescenta dependências utilizadas no ambiente de produção conteinerizado, como Gunicorn e o adaptador PostgreSQL.

## Configuração

Sem a variável `DB_ENGINE=postgresql`, a configuração atual utiliza SQLite no arquivo `db.sqlite3`, localizado na raiz do projeto.

Na execução local padrão, não é necessário configurar um servidor PostgreSQL.

A configuração de desenvolvimento possui valores padrão para facilitar a execução local. Entretanto, a chave secreta padrão não deve ser utilizada em ambientes compartilhados ou de produção. Nesses ambientes, configure variáveis de ambiente com valores seguros.

## Aplicar migrações

Execute:

```bash
python manage.py migrate
```

Esse comando cria ou atualiza as tabelas do banco de dados conforme as migrações do Django.

## Criar o primeiro superadministrador

Execute:

```bash
python manage.py shell
```

Em seguida, siga as instruções de [Primeiro superadministrador](primeiro-superadministrador.md).

## Iniciar o servidor

Execute:

```bash
python manage.py runserver
```

Por padrão, o servidor de desenvolvimento fica disponível em:

`http://127.0.0.1:8000/`

> O comando `runserver` é destinado ao desenvolvimento e aos testes. Não deve ser utilizado como servidor de produção.