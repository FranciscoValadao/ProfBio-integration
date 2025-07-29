# ProfBio Integration

Este é um sistema de integração entre o OJS (Open Journal Systems) e o DSpace, desenvolvido para o ProfBio. A aplicação permite visualizar o status das submissões no OJS e transferir submissões para o DSpace.

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](https://choosealicense.com/licenses/mit/) ![Made With Python](https://img.shields.io/badge/Made%20with%20-%20Python%203%20-%20blue?style=flat) ![Streamlit](https://img.shields.io/badge/Framework%20-%20Streamlit%20-%20orange) ![Static Badge](https://img.shields.io/badge/Mantained%20-%20No%20-%20red?style=flat)

## Funcionalidades

- Visualização do status das submissões no OJS.
- Transferência de submissões do OJS para o DSpace.
- Geração de relatórios em PDF das submissões.
- Manutenção de registros de submissões e execuções.

## Requisitos

- Python 3.11+
- Máquina ou container com acesso à rede
- OJS e DSpace configurados com as credenciais de acesso.

## Instalação

#### Caso esteja instalando em um container, o arquivo Dockerfile funcional está na raiz do projeto:

1. Clone o repositório:

   git clone https://github.com/FranciscoValadao/ProfBio-integration
2. Crie um arquivo .env na raiz do projeto e adicione as seguintes variáveis de ambiente:

   OJS=`<URL do OJS>`
   OJS_user=<Usuário de administração do OJS>
   OJS_pass=`<Senha do OJS>`
   OJS_key=`<Chave de API do OJS>`
   DSPACE=`<URL do DSpace>`
   DSPACE_user=<Usuário de administração do DSpace>
   DSPACE_pass=`<Senha do DSpace>`

   ROUTINE_HOUR=23
   ROUTINE_MINUTE=43
   TZ=America/Sao_Paulo

   SYS_USER=admin
   SYS_PASS=admin

   - Nota: As credenciais do DSpace deve ter seus caracteres especiais em notação ASCII. Ex.: 123+abc => 123%2Babc
4. Crie a Imagem:

   docker build -t profbiointegration .
   Considere o uso do comando sudo em sistemas linux. Ex.: sudo docker build -t profbiointegration .
5. Construa o container:

   **MAC/linux>**

   docker run --env-file .env -v "$(pwd)/reports:/app/reports" -v "$(pwd)/temp_files:/app/temp_files" -p 8501:8501  profbiointegration

   **Windows>**

   docker run --env-file .env -v "(path_da_sua_maquina)/reports:/app/reports" -v "(path_da_sua_maquina)/temp_files:/app/temp_files" -p 8501:8501 profbiointegration
6. Obtenha o a URL utilizando o comando

   sudo docker container logs `<containerhash>`

#### Caso esteja instalando em uma VM:

1. Clone o repositório:

   git clone https://github.com/FranciscoValadao/ProfBio-integration
2. Crie um ambiente virtual:

   python -m venv venv
3. e ative-o:

   ###### MAC/linux>

   source venv/bin/activate

   ###### Windows>

   venv\Scripts\activate
4. Instale as dependências:

   pip install -r requirements.txt
5. Crie um arquivo .env na raiz do projeto e adicione as seguintes variáveis de ambiente:

   OJS=`<URL do OJS>`
   OJS_user=<Usuário de administração do OJS>
   OJS_pass=`<Senha do OJS>`
   OJS_key=`<Chave de API do OJS>`
   DSPACE=`<URL do DSpace>`
   DSPACE_user=<Usuário de administração do DSpace>
   DSPACE_pass=`<Senha do DSpace>`

   ROUTINE_HOUR=23
   ROUTINE_MINUTE=43
   TZ=America/Sao_Paulo

   - Nota: As credenciais do DSpace deve ter seus caracteres especiais em notação ASCII. Ex.: 123+abc => 123%2Babc

## Uso

Inicializando a Aplicação:

- Para inicializar a aplicação, use o seguinte comando:

  streamlit run app.py
- Ao executar o comando acima, o site estará online e pronto para ser utilizado.

Executando a integração:

- Acessar a página [URL/reports_page], ler as instruções e clicar no botão "iniciar fluxo"

Gerando Relatórios

- Os relatórios em PDF são gerados após rodar o fluxo e salvos na pasta reports, ficando acessiveis pela interface web ao clicar no botâo "Download do Relatório".

Editando credenciais

- As credenciais de acesso podem ser editadas na página [URL/config_page]

Limpeza de Arquivos Temporários

- Arquivos temporários sao excluídos automaticamente caso o sistema esteja rodando continuamente.
- Caso contrario, as pastas temp_files e reports devem ser limpas periódicamente.

## Contribuindo

    1. Faça um fork do projeto.
    2. Crie uma branch para sua feature (git checkout -b feature/nova-feature).
    3. Commit suas mudanças (git commit -am 'Adiciona nova feature').
    4. Faça push para a branch (git push origin feature/nova-feature).
    5. Abra um Pull Request.

## Licença

Este projeto está licenciado sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.

## Suporte

Para suporte, mande um email para farialotti@gmail.com
