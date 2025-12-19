# 🌱 Grene API — Smart Plant Care Platform

![Python](https://img.shields.io/badge/Python-3.12+-blue?logo=python)
![Django](https://img.shields.io/badge/Django-REST%20Framework-darkgreen?logo=django)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?logo=docker)
![IoT](https://img.shields.io/badge/IoT-ESP32-orange)
![Status](https://img.shields.io/badge/Status-Em%20Desenvolvimento-success)

A **Grene API** é o backend central da plataforma **Grene**, responsável por integrar **dispositivos IoT (ESP32)**, **aplicações cliente** e um **backend Django robusto e escalável**.

O projeto simula um cenário real de produto, com foco em **boas práticas de backend**, **segurança**, **organização de domínio** e **preparação para produção com Docker**.

---

## 🎯 Visão para Recrutadores

Este projeto demonstra minha capacidade de construir um **backend completo do zero**, indo além de CRUDs simples, integrando:

- APIs REST seguras  
- Comunicação com dispositivos IoT  
- Autenticação moderna (JWT + API Key)  
- Dockerização e ambiente replicável  
- Scripts de seed e automação de dados  

O Grene foi pensado como um **produto real**, não apenas um projeto acadêmico.

---

## 📁 Estrutura do Projeto

```
Grene/
├── Grene/               # Configurações principais do Django
├── api/                 # Endpoints centrais e integração IoT
├── customer/            # Usuários, autenticação e perfis
├── plantCatalogue/      # Catálogo de plantas
├── landing/             # Landing page institucional
├── theme/               # Tema base e UI compartilhada
├── base_static/         # Assets base
├── static/              # Arquivos estáticos
│
├── docker-compose.yml   # Orquestração com Docker
├── Dockerfile           # Build da aplicação
├── .env                 # Variáveis de ambiente
├── manage.py            # CLI do Django
├── requirements.txt     # Dependências
├── codigo_arduino.c     # Código do ESP32
└── README.md
```

---

## 🔐 Autenticação & Segurança

- JWT para usuários  
- API Key exclusiva para dispositivos IoT  
- Separação clara entre:
  - rotas públicas
  - rotas autenticadas
  - rotas exclusivas de IoT
- Tratamento consistente de erros HTTP

---

## 🌿 Funcionalidades Principais

- CRUD de vasos (pots)
- Histórico e última leitura de sensores
- Catálogo público de plantas
- Sistema de favoritos
- Grupos de vasos
- Estatísticas por usuário
- Painel administrativo Django
- Integração com ESP32 via API Key

✔ **20 funcionalidades implementadas**

---

## 🚀 Como Rodar o Projeto (Docker – Recomendado)

### Pré-requisitos
- Docker
- Docker Compose

### Configuração inicial

Crie um arquivo `.env` na raiz do projeto:

```
DEBUG=True
SECRET_KEY=your-secret-key
```

### Subir os containers

```
docker compose up --build
```

A aplicação estará disponível em:

- API: http://localhost:8000/api/
- Admin: http://localhost:8000/admin/

---

## 👤 Criação do Superusuário (Obrigatório)

Após subir os containers, crie um superusuário:

```
docker compose exec web python manage.py createsuperuser
```

---

## 🌱 Popular Dados Iniciais

### Popular catálogo de plantas

```
docker compose exec web python manage.py populate_plants
```

### Criar dados de demonstração

```
docker compose exec web python manage.py seed_demo
```

---

## 🧠 Padrões de Projeto Utilizados

- Singleton
- Repository
- Factory Method
- Observer

Esses padrões garantem um código organizado, manutenível e escalável.

---

## 🔮 Roadmap

- Dashboard com gráficos em tempo real
- WebSockets
- Integração com MQTT
- CI/CD e deploy automatizado
- Aplicação mobile

---

## 💼 Considerações Finais

O **Grene API** demonstra domínio prático em backend moderno, Django REST Framework, integração IoT e Dockerização.

Um projeto pensado para **uso real**, com visão de produto e qualidade técnica.
