# Nossa Conquista — início do projeto

Aplicação web financeira em Django + PostgreSQL (Neon), preparada para uso compartilhado por duas pessoas e futura integração com Power BI.

## 1. Requisitos
- Python 3.11 ou superior
- Conta Neon com um projeto PostgreSQL
- Git (recomendado)

## 2. Preparar o ambiente

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

## 3. Configurar o Neon

1. No painel Neon, crie um projeto e um banco.
2. Em **Connection Details**, copie a connection string PostgreSQL.
3. Copie `.env.example` para `.env`.
4. Preencha `DATABASE_URL` com a connection string. Garanta `sslmode=require`.
5. Defina uma `SECRET_KEY` longa e aleatória.
6. Mantenha `.env` fora do Git: ele contém credenciais.

Para desenvolvimento local, se `DATABASE_URL` não estiver definida, o projeto usa SQLite temporariamente.

## 4. Criar tabelas e usuário administrador

```bash
python manage.py check
python manage.py makemigrations finance
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Abra http://127.0.0.1:8000/

## 5. Criar a família e os dois usuários

Na primeira versão, use `/admin/`:
1. Crie os usuários.
2. Crie uma `Family` chamada **Nossa Conquista**, moeda `BRL`.
3. Crie duas `FamilyMembership` ligando os dois usuários à família. O primeiro pode ser `OWNER` e o segundo `MEMBER`.
4. Cadastre contas e categorias para a família.

## 6. Segurança — importante antes de publicar

- Não compartilhe a connection string do Neon nem a `SECRET_KEY`.
- Não coloque credenciais em arquivos versionados.
- Configure HTTPS no serviço de hospedagem.
- O painel administrativo é uma ferramenta inicial; ainda precisamos implementar formulários com validação e autorização por família.
- Antes de produção, implementar testes de isolamento entre famílias e reforçar as permissões em todas as operações.
- Para o Power BI, criar um usuário PostgreSQL separado, somente leitura, e views específicas. Nunca usar a credencial administrativa da aplicação no Power BI.

## 7. Observação sobre o modelo financeiro

Transferências entre contas próprias não são receita nem despesa. Contas recorrentes são previsões; só entram nos totais realizados quando o pagamento for registrado. Amortização extra é separada da parcela normal.

## Próximas entregas
1. Cadastro guiado da família e convite do segundo usuário.
2. Formulário de movimentações responsivo.
3. Contas recorrentes e baixa de pagamentos.
4. Financiamento, histórico de saldo e amortizações.
5. Views SQL para Power BI.
