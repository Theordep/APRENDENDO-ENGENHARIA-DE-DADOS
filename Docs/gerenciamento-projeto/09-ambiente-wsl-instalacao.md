# 09 — Ambiente WSL Ubuntu: Instalação e Comandos

> **Regra do projeto:** tudo roda no **Ubuntu WSL**.  
> **Não usar:** Docker Desktop, PowerShell como ambiente principal, Agendador de Tarefas do Windows.

---

## Ambiente local documentado

| Item | Valor |
|------|-------|
| SO | Ubuntu 24.04.1 LTS (WSL2) |
| Kernel | `6.6.87.2-microsoft-standard-WSL2` |
| Usuário Linux | `pedroalmeida` |
| Senha Linux | ver [credenciais-local.md](./credenciais-local.md) *(não commitar no GitHub público)* |
| Pasta do projeto (WSL) | `/mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS` |
| Pasta do projeto (Windows) | `C:\TRABALHO-FINAL-ENGENHARIA-DE-DADOS` |
| Terminal | Ubuntu WSL integrado ao Cursor |
| Pacotes Python | **UV** (decisão fechada — doc `10`) |

### Como abrir o terminal correto no Cursor

1. `Ctrl + Shift + P` → **Terminal: Select Default Profile**
2. Escolher **Ubuntu (WSL)**
3. Abrir novo terminal: `` Ctrl + ` ``

### Atalho de ambiente (recomendado)

```bash
source /mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS/scripts/wsl-env.sh
```

Configura `PATH` (`/usr/bin/docker`, `uv`), `JAVA_HOME`, `DATABASE_URL` e entra na pasta do projeto.

### Navegar até o projeto

```bash
cd /mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS
```

| O que faz | Explicação |
|-----------|------------|
| `cd` | Muda de diretório |
| `/mnt/c/...` | No WSL, o disco `C:` do Windows fica montado em `/mnt/c` |

Verificar que está no lugar certo:

```bash
pwd
ls -la Docs/gerenciamento-projeto/
```

| Comando | O que faz |
|---------|-----------|
| `pwd` | Mostra o diretório atual (*print working directory*) |
| `ls -la` | Lista arquivos com detalhes (tamanho, permissões, ocultos) |

---

## Visão: o que vamos instalar (ordem)

```
1. Pacotes base do Ubuntu (build-essential, git, curl...)
2. Docker Engine no WSL (sem Docker Desktop)
3. Docker Compose (plugin)
4. Pyenv + Python 3.12
5. Pipx
6. UV (gerenciador de dependências)
7. Java (OpenJDK — exigido pelo Spark)
8. (Depois) Containers: PostgreSQL + MinIO via docker compose
```

Checklist de instalação:

- [ ] Seção 1 — Pacotes base
- [ ] Seção 2 — Docker Engine no WSL
- [ ] Seção 3 — Pyenv + Python
- [ ] Seção 4 — Pipx + UV
- [ ] Seção 5 — Java (Spark)
- [ ] Seção 6 — Git configurado
- [ ] Seção 7 — Subir Postgres + MinIO
- [ ] Seção 8 — Validar ambiente

---

## Seção 1 — Pacotes base do Ubuntu

Atualiza a lista de pacotes e instala ferramentas essenciais.

```bash
sudo apt update && sudo apt upgrade -y
```

| Parte | O que faz |
|-------|-----------|
| `sudo apt update` | Atualiza o índice de pacotes disponíveis |
| `sudo apt upgrade -y` | Instala atualizações (`-y` confirma automaticamente) |

```bash
sudo apt install -y \
  build-essential \
  curl \
  wget \
  git \
  ca-certificates \
  gnupg \
  lsb-release \
  zip \
  unzip \
  libssl-dev \
  zlib1g-dev \
  libbz2-dev \
  libreadline-dev \
  libsqlite3-dev \
  libncursesw5-dev \
  xz-utils \
  tk-dev \
  libxml2-dev \
  libxmlsec1-dev \
  libffi-dev \
  liblzma-dev
```

| Pacote | Para quê |
|--------|----------|
| `build-essential` | Compilador C/C++ (necessário para pyenv e algumas libs Python) |
| `curl` / `wget` | Baixar scripts e instaladores |
| `git` | Controle de versão |
| `libssl-dev`, `zlib1g-dev`... | Dependências para compilar Python via pyenv |

---

## Seção 2 — Docker Engine no WSL (sem Docker Desktop)

### 2.1 Instalar Docker via repositório oficial

```bash
# Adiciona a chave GPG oficial do Docker
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
```

| O que faz | Explicação |
|-----------|------------|
| `install -m 0755 -d` | Cria pasta para chaves com permissão correta |
| `curl -fsSL ... \| gpg --dearmor` | Baixa e converte a chave GPG do Docker |

```bash
# Adiciona o repositório Docker às fontes do apt
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
```

| O que faz | Explicação |
|-----------|------------|
| `dpkg --print-architecture` | Detecta arquitetura (amd64) |
| `tee ... docker.list` | Registra o repositório Docker no sistema |

```bash
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

| Pacote | O que é |
|--------|---------|
| `docker-ce` | Docker Engine (roda containers) |
| `docker-ce-cli` | Comando `docker` no terminal |
| `docker-compose-plugin` | Comando `docker compose` (com espaço) |

### 2.2 Permissão para usar Docker sem sudo

```bash
sudo usermod -aG docker $USER
```

| O que faz | Adiciona seu usuário ao grupo `docker` para não precisar de `sudo` em todo comando |

**Importante:** feche e reabra o terminal WSL (ou rode `newgrp docker`) para o grupo ter efeito.

### 2.3 Iniciar o serviço Docker no WSL

No WSL2, o Docker não inicia sozinho como no Linux nativo.

**Forma recomendada (script do projeto):**

```bash
bash scripts/start-docker.sh
```

**Ou manualmente:**

```bash
echo pedroalmeida | sudo -S service docker start
```

| O que faz | Inicia o daemon (processo) do Docker em background |

> **Importante:** mesmo passando a senha com `echo ... | sudo -S`, o terminal **sempre imprime**  
> `[sudo] password for pedroalmeida:` — isso **não significa que travou**.  
> Se não houver nova linha por vários minutos, pode ser `uv sync` ou Spark baixando JARs (pacotes grandes).

Verificar se funcionou:

```bash
docker --version
docker compose version
sudo docker run hello-world
```

| Comando | O que faz |
|---------|-----------|
| `docker --version` | Mostra versão instalada |
| `docker compose version` | Confirma que o Compose está disponível |
| `docker run hello-world` | Baixa e executa container de teste |

Saída esperada do hello-world: mensagem *"Hello from Docker!"*.

### 2.4 (Opcional) Iniciar Docker automaticamente ao abrir o WSL

Adicionar ao `~/.bashrc`:

```bash
echo '# Inicia Docker no WSL' >> ~/.bashrc
echo 'if ! pgrep -x dockerd > /dev/null; then sudo service docker start > /dev/null 2>&1; fi' >> ~/.bashrc
```

| O que faz | Se o Docker não estiver rodando, inicia ao abrir o terminal |

> Pode pedir senha do `sudo` na primeira vez de cada sessão.

### 2.5 Alternativa mais simples (se a oficial falhar)

```bash
sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker $USER
sudo service docker start
```

---

## Seção 3 — Pyenv + Python 3.12

O professor recomenda **pyenv** para gerenciar versões do Python.

### 3.1 Instalar pyenv

```bash
curl https://pyenv.run | bash
```

Adicionar ao shell:

```bash
cat >> ~/.bashrc << 'EOF'

# Pyenv
export PYENV_ROOT="$HOME/.pyenv"
[[ -d $PYENV_ROOT/bin ]] && export PATH="$PYENV_ROOT/bin:$PATH"
eval "$(pyenv init - bash)"
EOF

source ~/.bashrc
```

| O que faz | Configura pyenv para rodar em todo terminal novo |

### 3.2 Instalar Python 3.12

```bash
pyenv install 3.12.8
pyenv global 3.12.8
python --version
```

| Comando | O que faz |
|---------|-----------|
| `pyenv install 3.12.8` | Compila e instala Python 3.12.8 (pode demorar alguns minutos) |
| `pyenv global 3.12.8` | Define como versão padrão do sistema |

Definir Python local do projeto:

```bash
cd /mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS
pyenv local 3.12.8
```

Isso cria o arquivo `.python-version` na raiz do projeto.

---

## Seção 4 — Pipx + UV

> **Decisão do projeto:** usar **UV** exclusivamente (doc `10`). Não usar Poetry neste repositório.

### 4.1 Pipx

```bash
sudo apt install -y pipx
pipx ensurepath
source ~/.bashrc
```

| Ferramenta | Função |
|------------|--------|
| `pipx` | Instala ferramentas Python globalmente em ambientes isolados |

### 4.2 UV

```bash
pipx install uv
uv --version
```

| O que faz | Instala o gerenciador UV globalmente via pipx |

### 4.3 Criar ambiente do projeto

```bash
cd /mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS

uv venv
source .venv/bin/activate
uv sync                    # após pyproject.toml existir
uv add faker sqlalchemy psycopg2-binary   # exemplo
uv run python scripts/seed_database.py
```

| Comando | O que faz |
|---------|-----------|
| `uv venv` | Cria `.venv/` na raiz do projeto em `/mnt/c/...` |
| `uv sync` | Instala dependências do `pyproject.toml` / `uv.lock` |
| `uv run` | Executa comando dentro do venv sem ativar manualmente |

---

## Seção 5 — Java (necessário para Apache Spark)

O Spark precisa de Java instalado.

```bash
sudo apt install -y openjdk-17-jdk
java -version
```

| O que faz | Instala OpenJDK 17 e permite verificar a versão |

Definir `JAVA_HOME` (adicionar ao `~/.bashrc`):

```bash
echo 'export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64' >> ~/.bashrc
echo 'export PATH=$JAVA_HOME/bin:$PATH' >> ~/.bashrc
source ~/.bashrc
```

---

## Seção 6 — Git

```bash
git --version

git config --global user.name "Seu Nome"
git config --global user.email "seu.email@exemplo.com"
```

| Comando | O que faz |
|---------|-----------|
| `git config --global user.name` | Nome que aparece nos commits |
| `git config --global user.email` | E-mail dos commits |

---

## Seção 7 — Subir PostgreSQL + MinIO (quando docker-compose existir)

> O arquivo `docker/docker-compose.yml` será criado na próxima etapa do projeto.  
> Comandos previstos:

```bash
cd /mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS

# Garante que o Docker está rodando
sudo service docker start

# Sobe os containers em background
docker compose -f docker/docker-compose.yml up -d

# Lista containers ativos
docker compose -f docker/docker-compose.yml ps

# Ver logs do Postgres
docker compose -f docker/docker-compose.yml logs postgres

# Ver logs do MinIO
docker compose -f docker/docker-compose.yml logs minio
```

| Comando | O que faz |
|---------|-----------|
| `docker compose up -d` | Cria e inicia containers (*detached* = em background) |
| `docker compose ps` | Status dos containers |
| `docker compose logs <serviço>` | Exibe logs para debug |

### Parar os containers

```bash
docker compose -f docker/docker-compose.yml down
```

| O que faz | Para e remove containers (volumes de dados podem ser preservados conforme config) |

### Acessos previstos (após compose)

| Serviço | URL / Host | Porta |
|---------|------------|-------|
| PostgreSQL | `localhost` | `5432` |
| MinIO API | `http://localhost:9000` | 9000 |
| MinIO Console | `http://localhost:9001` | 9001 |

Credenciais: [credenciais-local.md](./credenciais-local.md)

### Testar conexão PostgreSQL

```bash
# Via container (quando estiver no ar)
docker compose -f docker/docker-compose.yml exec postgres \
  psql -U entregasatc -d entregasatc -c "SELECT version();"
```

| Parte | O que faz |
|-------|-----------|
| `docker compose exec postgres` | Executa comando dentro do container postgres |
| `psql -U ... -d ... -c "..."` | Roda SQL direto no banco |

---

## Seção 8 — Validar ambiente completo

Script mental de validação — rode um por um:

```bash
# 1. Sistema
uname -a
lsb_release -a

# 2. Docker
sudo service docker start
docker ps

# 3. Python
python --version
uv --version

# 4. Java
java -version

# 5. Git
git --version

# 6. Projeto
cd /mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS && ls Docs/gerenciamento-projeto/
```

---

## Comandos úteis do dia a dia

### WSL / sistema

| Comando | O que faz |
|---------|-----------|
| `htop` | Monitor de processos (instalar: `sudo apt install htop`) |
| `df -h` | Espaço em disco |
| `free -h` | Memória RAM |
| `exit` | Fecha sessão WSL |

### Docker

| Comando | O que faz |
|---------|-----------|
| `docker ps -a` | Todos os containers (ativos e parados) |
| `docker images` | Imagens baixadas |
| `docker system prune` | Limpa recursos não usados (cuidado) |
| `docker compose down -v` | Para containers e **apaga volumes** |

### Python / UV

| Comando | O que faz |
|---------|-----------|
| `uv add faker` | Adiciona dependência ao `pyproject.toml` |
| `uv run python scripts/seed_database.py` | Roda script no venv do projeto |
| `source .venv/bin/activate` | Ativa o ambiente virtual manualmente |

---

## Problemas comuns no WSL

### Docker: `Cannot connect to the Docker daemon`

```bash
sudo service docker start
```

Se persistir, verificar se está no grupo docker:

```bash
groups
# deve listar "docker"
```

### Permissão negada em arquivos do `/mnt/c`

Arquivos no disco Windows podem ter permissões diferentes. Se der erro, ajustar permissões ou rodar com usuário correto.

> **Decisão fechada:** o projeto permanece em `/mnt/c/TRABALHO-FINAL-ENGENHARIA-DE-DADOS` (doc `10`).

### `pyenv install` muito lento ou falha

Instalar dependências de compilação (Seção 1) e tentar de novo:

```bash
sudo apt install -y make llvm libncursesw5-dev
pyenv install 3.12.8
```

---

## O que NÃO fazer neste ambiente

| Evitar | Usar em vez disso |
|--------|-------------------|
| Docker Desktop | `sudo service docker start` + Docker Engine no WSL |
| PowerShell para pipeline | Terminal Ubuntu WSL no Cursor |
| `cron` / Task Scheduler | Airflow (Astro CLI) |
| Instalar tudo no Windows nativo | WSL Ubuntu para consistência com a aula |

---

## Próximo passo após instalação

1. Concluir checklist da Seção 8
2. Criar `docker/docker-compose.yml`
3. Rodar `docker compose up -d`
4. Aplicar DDL + seed (doc `05` e `sql/ddl_origem_postgresql.sql`)

→ Voltar ao [08 — Checklist e próximos passos](./08-checklist-e-proximos-passos.md)
