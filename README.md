# Marketplace de Serviços Digitais

Aplicação web acadêmica desenvolvida em Django para aproximar clientes de profissionais e serviços digitais. O projeto inclui catálogo, pedidos, autenticação, área administrativa, contato, relatórios e integração com Supabase.

Desenvolvido no curso de **Desenvolvimento de Software Multiplataforma** da **Fatec Praia Grande**, durante o 3º semestre.

## Funcionalidades

- Cadastro, login, alteração de senha e recuperação de senha.
- Perfis de cliente e administrador.
- Catálogo com busca, categoria, faixa de preço e ordenação.
- Cadastro, edição e exclusão de serviços e categorias.
- Consulta de produtos externos pela Fake Store API.
- Criação e acompanhamento dos pedidos.
- Formulário e gerenciamento de mensagens de contato.
- Página institucional com integrantes obtidos do Supabase.
- Relatórios administrativos.
- API REST de categorias.

## Tecnologias

- Python
- Django 6.1
- Django REST Framework
- SQLite ou banco configurado por `DATABASE_URL`
- Supabase
- Pillow
- WhiteNoise
- Gunicorn
- HTML e CSS

## Estrutura principal

| Caminho | Descrição |
| --- | --- |
| `app/` | Serviços, categorias, pedidos, relatórios e API |
| `contato/` | Formulário e administração das mensagens |
| `login/` | Autenticação, perfis e recuperação de senha |
| `projeto/` | Configurações do projeto Django |
| `templates/` | Templates compartilhados |
| `media/` | Arquivos enviados pela aplicação |
| `manage.py` | Utilitário administrativo do Django |
| `requirements.txt` | Dependências do projeto |
| `.env.example` | Modelo das variáveis de ambiente |

## Pré-requisitos

- Python compatível com Django 6.1.
- `pip` e `venv`.
- Conta e projeto no Supabase para a página de integrantes.

## Instalação no Windows

Execute os comandos no PowerShell, dentro da pasta que contém `manage.py`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edite o arquivo `.env` e substitua os valores de exemplo. Mantenha o arquivo fora do controle de versão.

### Variáveis de ambiente

| Variável | Obrigatória | Uso |
| --- | --- | --- |
| `DEBUG` | Não | `True` em desenvolvimento e `False` em produção. |
| `SECRET_KEY` | Em produção | Chave secreta utilizada pelo Django. |
| `ALLOWED_HOSTS` | Em produção | Hosts separados por vírgula. |
| `CSRF_TRUSTED_ORIGINS` | Em produção | Origens HTTPS confiáveis, separadas por vírgula. |
| `DATABASE_URL` | Não | URL de PostgreSQL ou outro banco suportado pelo `dj-database-url`. |
| `SUPABASE_URL` | Sim | URL do projeto Supabase. |
| `SUPABASE_KEY` | Sim | Chave pública do projeto Supabase. |
| `EMAIL_BACKEND` | Não | Backend usado para envio de e-mails. |
| `EMAIL_HOST` | Para SMTP | Servidor de e-mail. |
| `EMAIL_PORT` | Para SMTP | Porta do servidor. |
| `EMAIL_HOST_USER` | Para SMTP | Usuário SMTP. |
| `EMAIL_HOST_PASSWORD` | Para SMTP | Senha ou senha de aplicativo SMTP. |
| `EMAIL_USE_TLS` | Para SMTP | Habilita TLS quando `True`. |
| `DEFAULT_FROM_EMAIL` | Não | Remetente padrão das mensagens. |

Sem `DATABASE_URL`, o projeto cria e utiliza o banco SQLite em `db.sqlite3`.

A tabela `integrantes` no Supabase deve possuir os campos `id`, `nome`, `cargo`, `biografia` e `foto_url`.

## Inicialização

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Acesse <http://127.0.0.1:8000/>.

O painel administrativo padrão está disponível em <http://127.0.0.1:8000/admin/>.

## Configuração de e-mail

Por padrão, as mensagens de redefinição de senha são exibidas no terminal. Para enviar mensagens por SMTP, configure no `.env`:

```dotenv
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=servidor-smtp-do-provedor
EMAIL_PORT=587
EMAIL_HOST_USER=usuario-smtp
EMAIL_HOST_PASSWORD=senha-ou-senha-de-aplicativo
EMAIL_USE_TLS=True
DEFAULT_FROM_EMAIL=endereco-remetente-autorizado
```

Use sempre credenciais fornecidas pelo provedor e não publique valores reais.

## Rotas principais

| Rota | Uso |
| --- | --- |
| `/` | Página inicial |
| `/quem-somos/` | Informações institucionais e equipe |
| `/servicos` | Catálogo de serviços |
| `/produtos/` | Produtos e serviços |
| `/contato/` | Formulário de contato |
| `/login/` | Login |
| `/login/cadastro/` | Cadastro de usuário |
| `/login/recuperar-senha/` | Solicitação de redefinição de senha |
| `/pedidos/` | Pedidos do usuário autenticado |
| `/relatorios/` | Relatórios administrativos |
| `/categoria-api/` | API de categorias |

Os recursos administrativos exigem autenticação e perfil correspondente.

## Verificação

```powershell
python manage.py check
python manage.py test
```

## Autor

ALLAN SILVA BEZERRA — FATEC Praia Grande.
