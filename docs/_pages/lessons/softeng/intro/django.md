---

layout: home  
author\_profile: true  
title: Instalando o Django no Windows  
permalink: /lessons/softeng/intro/django/  
sidebar:  
nav: "softeng-intro"

---

Criado em Março de 2023 por _Maxwell Anderson_

![Gato estudando usando óculos. Prompt: Create an image of a cat studying software engineering](../../../../assets/images/gpt/cat_studying_glasses3.jpg)Gato estudando Engenharia de Software.Fonte: gerado por IA com Bing por Maxwell Anderson (2023)

> Se o gato consegue, você conseguirá.

## Introdução

O Django é um framework web de código aberto, escrito em Python, que segue o padrão de projeto Model-Template-View (MTV). Ele é gratuito e de código aberto, licenciado sob a licença BSD. O Django foi desenvolvido para facilitar a criação de aplicações web complexas de forma rápida e eficiente.

O Django é um framework de alto nível, que permite que você se concentre no desenvolvimento de aplicações web sem se preocupar com a infraestrutura.

## Instalação

Realize os passos abaixo para instalar o Django no Windows utilizando o `uv`:

1. Abra o Terminal do Windows ou o PowerShell na pasta onde deseja criar seu projeto e inicialize o projeto com o `uv`:

```powershell
uv init meu-projeto
cd meu-projeto
```

2. Adicione o Django como dependência do projeto (o `uv` criará automaticamente o ambiente virtual `.venv`, o `pyproject.toml` e o `uv.lock`):

```powershell
uv add django
```

   > Caso esteja clonando um projeto já existente com `pyproject.toml` e `uv.lock`, execute apenas `uv sync`.

3. Após o término da instalação, digite o comando abaixo para verificar a versão do Django instalada dentro do ambiente do projeto:

```powershell
uv run django-admin --version
```

Pronto! O Django foi instalado com sucesso no Windows.

Agora você poderá seguir para a próxima aula.

[Índice](/lessons/softeng/)