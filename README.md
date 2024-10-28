# ProfBio Integration

Este é um sistema de integração entre o OJS (Open Journal Systems) e o DSpace, desenvolvido para o ProfBio. A aplicação permite visualizar o status das submissões no OJS e transferir submissões para o DSpace.

## Etiquetas

[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](https://choosealicense.com/licenses/mit/)

![Made With Python](https://img.shields.io/badge/Made%20with%20-%20Python%203%20-%20blue?style=flat)

![Streamlit](https://img.shields.io/badge/Framework%20-%20Streamlit%20-%20orange)

![Static Badge](https://img.shields.io/badge/Mantained%20-%20No%20-%20red?style=flat)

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

1. Clone o repositório:

git clone https://github.com/FranciscoValadao/ProfBio-integration

2. Crie um ambiente virtual e ative-o:

python -m venv venv
source venv/bin/activate  # No Windows, use `venv\Scripts\activate`

3. Instale as dependências:

pip install -r requirements.txt

4. Crie um arquivo .env na raiz do projeto e adicione as seguintes variáveis de ambiente:

    OJS=<URL do OJS>
    OJS_user=<Usuário de administração do OJS>
    OJS_pass=<Senha do OJS>
    OJS_key=<Chave de API do OJS>
    DSPACE=<URL do DSpace>
    DSPACE_user=<Usuário de administração do DSpace>
    DSPACE_pass=<Senha do DSpace>

## Uso
Executando a Aplicação
Para executar a aplicação, use o seguinte comando:

streamlit run app.py

Gerando Relatórios
O fluxo pode ser iniciado na rota [http://<URL>/reports_page].
Os relatórios em PDF são gerados automaticamente e salvos na pasta reports, ficando acessiveis pela interface web.

Limpeza de Arquivos Temporários
Arquivos temporários sao excluídos automaticamente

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

