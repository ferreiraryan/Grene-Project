# 🌱 Grene — Plataforma Full Stack de Monitoramento Inteligente de Plantas

![Python](https://img.shields.io/badge/Python-3.12+-blue?logo=python)
![Django](https://img.shields.io/badge/Django-Full%20Stack-darkgreen?logo=django)
![Tailwind](https://img.shields.io/badge/TailwindCSS-UI%20Moderna-38bdf8?logo=tailwindcss)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?logo=docker)
![IoT](https://img.shields.io/badge/IoT-ESP32-orange)

O **Grene** é uma **plataforma full stack** para **monitoramento e cuidado inteligente de plantas**, unindo **frontend moderno**, **backend robusto** e **integração com dispositivos IoT (ESP32)**.

O projeto oferece uma **interface visual bonita e funcional**, construída com **Django Templates + Tailwind CSS**, além de uma **API REST segura** para comunicação entre sensores, usuários e banco de dados.

---

## 🎯 Visão para Recrutadores

O Grene demonstra domínio **full stack**, cobrindo todo o ciclo de uma aplicação real:

- UI moderna e responsiva com Tailwind  
- Backend em Django REST  
- Integração com hardware (IoT)  
- Autenticação segura  
- Dockerização e automação de dados  

Não é apenas uma API — é um **produto completo**, pronto para evolução.

---

## 🖥️ Frontend (Django + Tailwind)

O frontend do Grene é parte essencial do projeto e foi desenvolvido com foco em **experiência do usuário**.

### Destaques do Frontend

- Interface moderna com **Tailwind CSS**
- Catálogo visual de plantas (diversas espécies)
- Visualização clara de vasos e dados
- Tema base reutilizável
- Layout responsivo

Apps relacionados ao frontend:
- `plantCatalogue` — catálogo visual de plantas  
- `landing` — página institucional  
- `theme` — componentes e estilos compartilhados  

---

## 🔧 Backend & API

O backend é responsável por toda a **regra de negócio** e **integração de dados**.

- Autenticação de usuários (JWT)
- Autenticação de dispositivos IoT (API Key)
- Gestão de vasos, plantas e grupos
- Histórico e última leitura de sensores
- Estatísticas por usuário
- Painel administrativo Django

---

## 📁 Estrutura do Projeto

```text
Grene/
├── Grene/               # Configurações principais do Django
├── api/                 # API REST e integração IoT
├── customer/            # Usuários, autenticação e perfis
├── plantCatalogue/      # Frontend: catálogo de plantas
├── landing/             # Frontend: landing page
├── theme/               # Frontend: tema e componentes
├── base_static/         # Assets base
├── static/              # Arquivos estáticos
│
├── docker-compose.yml   # Docker Compose
├── Dockerfile           # Build da aplicação
├── .env                 # Variáveis de ambiente
├── manage.py            # CLI Django
├── requirements.txt     # Dependências
├── codigo_arduino.c     # Código do ESP32
└── README.md
```

---

## 🔐 Autenticação & Segurança

- JWT para usuários
- API Key exclusiva para dispositivos IoT
- Rotas separadas por nível de acesso
- Tratamento consistente de erros HTTP

---

## 🚀 Como Rodar o Projeto (Docker – Recomendado)

### Pré-requisitos
- Docker
- Docker Compose

### Subir o ambiente

```bash
docker compose up --build
```

Acesse:
- App Web: http://localhost:8000/
- API: http://localhost:8000/api/
- Admin: http://localhost:8000/admin/

---

## 👤 Criação do Superusuário (Obrigatório)

```bash
docker compose exec web python manage.py createsuperuser
```

---

## 🌱 Popular Dados Iniciais

### Catálogo de plantas
```bash
docker compose exec web python manage.py populate_plants
```

### Dados de demonstração
```bash
docker compose exec web python manage.py seed_demo
```

---

## 🧠 Padrões de Projeto Utilizados

- Singleton
- Repository
- Factory Method
- Observer

---

## 🔮 Roadmap

- Dashboard visual com gráficos
- Atualizações em tempo real
- MQTT para IoT
- App mobile dedicado
- Deploy com CI/CD

---

## 💼 Considerações Finais

O **Grene** é um projeto **full stack real**, combinando frontend moderno, backend sólido e integração com hardware.

Ideal para demonstrar habilidades **Full Stack + IoT** em um único projeto.
