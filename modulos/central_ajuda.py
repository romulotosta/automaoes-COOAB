
import streamlit as st


def limpar_pesquisa_ajuda():
    st.session_state["busca_central_ajuda"] = ""
    st.session_state["termo_pesquisa_ajuda"] = ""

def render_central_ajuda():

    st.title("📚 Central de Ajuda")

    st.caption(
        "Encontre orientações, tire dúvidas e aprenda a utilizar "
        "as funcionalidades do sistema."
    )

    st.divider()

    # PESQUISA

    st.subheader("🗨️ Como podemos ajudar?")

    col_busca, col_pesquisar, col_limpar = st.columns([6, 1.5, 1.2])

    with col_busca:
        busca = st.text_input(
            "Pesquisar na Central de Ajuda",
            placeholder="Digite sua dúvida",
            label_visibility="collapsed",
            key="busca_central_ajuda",
            on_change=lambda: st.session_state.update({
                "termo_pesquisa_ajuda": st.session_state["busca_central_ajuda"].strip()
            }),
        )

    with col_pesquisar:
        pesquisar = st.button(
            "🔎 Pesquisar",
            use_container_width=True,
            key="btn_pesquisar_ajuda",
        )

    with col_limpar:
        st.button(
            "🧹 Limpar",
            use_container_width=True,
            key="btn_limpar_ajuda",
            on_click=limpar_pesquisa_ajuda,
        )

    if "termo_pesquisa_ajuda" not in st.session_state:
        st.session_state.termo_pesquisa_ajuda = ""

    if pesquisar:
        st.session_state.termo_pesquisa_ajuda = busca.strip()



    # CONTEÚDOS DISPONÍVEIS

    st.divider()

    st.subheader("📖 Explore os conteúdos")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("##### 🚀 Primeiros passos")
            st.caption(
                "Conheça o sistema e aprenda a navegar "
                "pelas funcionalidades."
            )

            if st.button(
                "Consultar conteúdo",
                key="ajuda_primeiros_passos",
                use_container_width=True,
            ):
                st.session_state.ajuda_topico = "primeiros_passos"

        with st.container(border=True):
            st.markdown("##### 📊 Cruzamento Previdenciário")
            st.caption(
                "Entenda o envio das bases, as etapas de "
                "processamento e os resultados."
            )

            if st.button(
                "Consultar conteúdo",
                key="ajuda_cruzamento",
                use_container_width=True,
            ):
                st.session_state.ajuda_topico = "cruzamento"

        with st.container(border=True):
            st.markdown("##### 📂 Processamento SIRC")
            st.caption(
                "Saiba como importar arquivos, processar "
                "registros e gerar os lotes."
            )

            if st.button(
                "Consultar conteúdo",
                key="ajuda_sirc",
                use_container_width=True,
            ):
                st.session_state.ajuda_topico = "sirc"

    with col2:
        with st.container(border=True):
            st.markdown("##### 📁 Arquivos e importações")
            st.caption(
                "Consulte os formatos aceitos e os cuidados "
                "necessários com os arquivos."
            )

            if st.button(
                "Consultar conteúdo",
                key="ajuda_arquivos",
                use_container_width=True,
            ):
                st.session_state.ajuda_topico = "arquivos"

        with st.container(border=True):
            st.markdown("##### 📈 Indicadores e relatórios")
            st.caption(
                "Aprenda a interpretar os resultados e "
                "exportar as planilhas."
            )

            if st.button(
                "Consultar conteúdo",
                key="ajuda_relatorios",
                use_container_width=True,
            ):
                st.session_state.ajuda_topico = "relatorios"

        with st.container(border=True):
            st.markdown("##### ⚠️ Problemas frequentes")
            st.caption(
                "Encontre orientações para resolver erros "
                "e dificuldades de utilização."
            )

            if st.button(
                "Consultar conteúdo",
                key="ajuda_problemas",
                use_container_width=True,
            ):
                st.session_state.ajuda_topico = "problemas"

    # CONTEÚDO DOS TÓPICOS

    topicos = {        
        "primeiros_passos": {
            "titulo": "🚀 Primeiros passos",
            "descricao": (
                "Manual de introdução ao sistema de Automações COOAB. "
                "Conheça suas funcionalidades, formas de acesso e "
                "orientações para utilização."
            ),
            "conteudos": [

                (
                    "📌 1. Apresentação do sistema",
                    """
        O sistema **Automações COOAB | Rioprevidência** foi desenvolvido
        para apoiar e automatizar atividades administrativas e operacionais
        da Coordenadoria responsável pelas rotinas de automação.

        A plataforma reúne funcionalidades que permitem executar
        processamentos, realizar cruzamentos de informações previdenciárias,
        integrar dados e acompanhar atividades realizadas pelos usuários.

        O sistema possui módulos independentes, organizados em um menu
        lateral para facilitar a navegação.
        """
                ),

                (
                    "🎯 2. Objetivo do sistema",
                    """
        O principal objetivo é proporcionar maior agilidade, organização
        e padronização na execução das atividades operacionais.

        Entre suas finalidades estão:

        - Automatizar rotinas de processamento de informações.
        - Realizar cruzamentos entre diferentes bases de dados.
        - Auxiliar na identificação de registros previdenciários.
        - Preparar arquivos para integração com o SIRC.
        - Disponibilizar indicadores e resultados dos processamentos.
        - Facilitar o acompanhamento das atividades executadas.

        **Importante:** os resultados produzidos devem ser utilizados
        conforme as regras e procedimentos institucionais aplicáveis.
        """
                ),

                (
                    "💻 3. Requisitos para utilização",
                    """
        Para utilizar o sistema, o usuário deverá observar os seguintes
        requisitos:

        **Acesso:**
        - Possuir usuário e senha da rede institucional.
        - Ter autorização para acessar a aplicação.
        - Estar conectado à rede ou ao ambiente autorizado para acesso.

        **Arquivos:**
        - Utilizar arquivos disponibilizados pelas fontes oficiais.
        - Observar os formatos exigidos por cada módulo.
        - Verificar a integridade dos arquivos antes do processamento.

        **Navegação:**
        - Utilizar um navegador atualizado.
        - Manter a conexão durante operações de processamento.
        """
                ),

                (
                    "🔐 4. Como acessar o sistema",
                    """
        O acesso ao sistema é realizado por meio da autenticação
        da rede institucional.

        **Passo a passo:**

        1. Abra o endereço disponibilizado para acesso ao sistema.
        2. Aguarde a apresentação da tela de login.
        3. Informe seu usuário de rede.
        4. Informe sua senha institucional.
        5. Clique no botão **Entrar**.
        6. Após a autenticação, o sistema apresentará a página inicial.

        **Atenção:** caso não consiga acessar, confira suas credenciais
        e verifique se possui autorização para utilização da aplicação.

        Em caso de persistência do problema, solicite apoio ao responsável
        pelo sistema ou à equipe de suporte institucional.
        """
                ),

                (
                    "🧭 5. Conhecendo o menu lateral",
                    """
        O menu lateral concentra os principais módulos do sistema.

        **🏠 Página Inicial**

        Apresenta a página de entrada do sistema, com informações
        gerais e acesso às funcionalidades disponíveis.

        **📊 Cruzamento Previdenciário**

        Permite realizar cruzamentos entre relatórios do SICOPREV,
        CADPREV e bases do SIGRH, disponibilizando resultados,
        indicadores e planilhas para download.

        **⚙️ Integração SIRC**

        Disponibiliza funcionalidades para processamento de bases
        e preparação de registros destinados à integração com o SIRC.

        **🔌 APIs**

        Reúne as funcionalidades relacionadas às integrações
        e serviços disponibilizados por APIs.

        **📚 Central de Ajuda**

        Disponibiliza manuais, orientações e informações sobre
        a utilização dos módulos.

        **🚪 Sair**

        Encerra a sessão do usuário no sistema.
        """
                ),

                (
                    "📖 6. Passo a passo para utilizar os módulos",
                    """
        A utilização dos módulos segue, de maneira geral,
        um fluxo operacional.

        **Etapa 1 — Seleção do módulo**

        No menu lateral, escolha a funcionalidade que deseja utilizar.

        **Etapa 2 — Leitura das instruções**

        Verifique as orientações apresentadas na tela e identifique
        os arquivos ou informações necessários.

        **Etapa 3 — Preparação dos dados**

        Selecione os arquivos exigidos pelo módulo, observando
        os formatos e as estruturas esperadas.

        **Etapa 4 — Execução**

        Acione o botão correspondente para iniciar a operação.

        **Etapa 5 — Acompanhamento**

        Quando disponível, acompanhe o andamento do processamento
        e observe eventuais mensagens apresentadas pelo sistema.

        **Etapa 6 — Consulta dos resultados**

        Após a conclusão, verifique os indicadores, registros
        e resultados disponibilizados.

        **Etapa 7 — Exportação**

        Quando houver essa funcionalidade, realize o download
        dos arquivos resultantes.
        """
                ),

                (
                    "✅ 7. Boas práticas de utilização",
                    """
        Para garantir uma utilização adequada do sistema,
        recomenda-se:

        - Conferir os arquivos antes de enviá-los.
        - Utilizar sempre as versões corretas das bases.
        - Não modificar cabeçalhos ou estruturas dos arquivos
        sem orientação técnica.
        - Evitar executar operações repetidamente sem verificar
        o resultado da execução anterior.
        - Aguardar a conclusão dos processamentos.
        - Conferir os resultados antes de utilizá-los em outras rotinas.
        - Consultar os manuais específicos de cada módulo.
        """
                ),

                (
                    "🔒 8. Segurança das informações",
                    """
        O sistema pode processar informações pessoais e dados
        previdenciários que exigem cuidados especiais.

        Por isso, o usuário deverá:

        - Não compartilhar suas credenciais de acesso.
        - Não disponibilizar arquivos institucionais a pessoas
        não autorizadas.
        - Não armazenar informações em locais não autorizados.
        - Utilizar os dados exclusivamente para finalidades institucionais.
        - Respeitar as normas internas de segurança da informação
        e proteção de dados pessoais.
        - Encerrar a sessão ao finalizar suas atividades.

        O tratamento das informações deverá observar as normas
        institucionais e a legislação aplicável, especialmente
        a Lei Geral de Proteção de Dados Pessoais (LGPD).
        """
                ),

                (
                    "❓ 9. Dúvidas e orientações gerais",
                    """
        Caso encontre dificuldades durante a utilização:

        1. Verifique se está utilizando o módulo correto.
        2. Consulte o manual específico disponível na Central de Ajuda.
        3. Confira se os arquivos selecionados atendem aos requisitos.
        4. Observe as mensagens de erro apresentadas pelo sistema.
        5. Caso o problema persista, encaminhe a ocorrência
        ao responsável pelo sistema ou à equipe de suporte.

        **A Central de Ajuda será atualizada gradualmente**,
        conforme forem elaborados os manuais específicos
        e documentadas novas funcionalidades.
        """
                ),

            ],
        },


        
        "cruzamento": {
            "titulo": "📊 Cruzamento Previdenciário",
            "descricao": (
                "Aprenda a importar as bases previdenciárias, executar "
                "os cruzamentos e interpretar os resultados."
            ),
            "conteudos": [
                (
                    "1. Conhecendo o módulo",
                    """
        O módulo Cruzamento Previdenciário foi desenvolvido para
        automatizar o cruzamento de informações entre diferentes
        bases de dados previdenciárias.

        O objetivo é identificar registros coincidentes entre as bases,
        auxiliando nas atividades de conferência e análise dos dados.

        O cruzamento utiliza o CPF como principal chave de identificação.
        """
                ),
                (
                    "2. Bases de dados utilizadas",
                    """
        Para realizar o processamento, são utilizadas as seguintes bases:

        **SICOPREV**
        Relatório contendo informações previdenciárias utilizadas
        no cruzamento.

        **CADPREV**
        Relatório utilizado para complementar as informações
        e identificar registros correspondentes.

        **SIGRH**
        São utilizadas quatro bases:

        - Inativos Civis;
        - Inativos Militares;
        - Pensionistas;
        - Pensão Concedida.

        É importante selecionar os arquivos correspondentes
        a cada categoria.
        """
                ),
                (
                    "3. Preparação dos arquivos",
                    """
        Antes de iniciar o processamento, organize os arquivos
        necessários.

        Confira os seguintes pontos:

        1. Verifique se todos os relatórios foram obtidos nas
        respectivas bases de origem.
        2. Confira se os arquivos estão atualizados.
        3. Verifique se os arquivos possuem os cabeçalhos esperados.
        4. Confira se as colunas de identificação estão preenchidas.
        5. Certifique-se de que os arquivos não estão corrompidos.

        **Formatos utilizados:**
        - XLS;
        - XLSX;
        - CSV.

        Evite modificar os nomes das colunas e a estrutura
        original dos relatórios.
        """
                ),
                (
                    "4. Como realizar a importação",
                    """
        Para importar as bases:

        1. Acesse Cruzamento Previdenciário pelo menu lateral.
        2. Localize os campos destinados à seleção dos arquivos.
        3. Selecione o relatório SICOPREV.
        4. Selecione o relatório CADPREV.
        5. Selecione as quatro bases do SIGRH.
        6. Confira se todos os arquivos obrigatórios foram selecionados.

        Após a seleção, verifique se os arquivos correspondem
        às categorias indicadas na tela.
        """
                ),
                (
                    "5. Executando o cruzamento",
                    """
        Após selecionar todos os arquivos obrigatórios:

        1. Confira novamente os arquivos selecionados.
        2. Clique no botão Executar Processamento.
        3. Aguarde a leitura e o tratamento das bases.
        4. Aguarde a execução dos cruzamentos.
        5. Após a conclusão, consulte os resultados apresentados.

        O sistema realiza a padronização dos CPFs e utiliza
        essa informação para localizar registros correspondentes
        entre as bases.

        **Atenção:** evite atualizar a página ou iniciar outro
        processamento enquanto a operação estiver em andamento.
        """
                ),
                (
                    "6. Entendendo os resultados",
                    """
        Após o processamento, o sistema apresenta informações
        sobre os registros identificados.

        Os resultados podem incluir:

        - Quantitativos de registros localizados;
        - Distribuição dos registros por categoria;
        - Informações correspondentes às bases utilizadas;
        - Indicadores e estimativas de impacto financeiro.

        Os resultados devem ser utilizados como apoio à análise
        e conferência das informações previdenciárias.

        A identificação de um CPF em mais de uma base não significa,
        isoladamente, a existência de irregularidade.
        """
                ),
                (
                    "7. Indicadores e impacto financeiro",
                    """
        Os indicadores permitem visualizar os quantitativos
        encontrados em cada categoria.

        O sistema também apresenta uma estimativa de impacto
        financeiro a partir dos valores disponíveis nos registros
        utilizados no processamento.

        **Importante:** os valores apresentados devem ser interpretados
        considerando a qualidade e a atualização das bases de origem.

        A estimativa não substitui a análise técnica e administrativa
        dos registros identificados.
        """
                ),
                (
                    "8. Exportação dos resultados",
                    """
        Após a conclusão do processamento, é possível realizar
        a exportação das planilhas resultantes.

        Os arquivos são disponibilizados em formato CSV.

        Para exportar:

        1. Localize a seção de resultados.
        2. Identifique a planilha desejada.
        3. Clique na opção de download correspondente.
        4. Salve o arquivo em uma pasta de trabalho organizada.

        Recomenda-se preservar os arquivos exportados para
        consultas e conferências posteriores.
        """
                ),
                (
                    "9. Problemas frequentes",
                    """
        **Arquivo obrigatório não selecionado**

        Confira se todos os relatórios exigidos foram importados.

        **Erro durante a leitura dos arquivos**

        Verifique o formato, os cabeçalhos e a integridade dos arquivos.

        **Nenhum registro localizado**

        Confira se os CPFs estão preenchidos corretamente e se
        os registros constam nas bases utilizadas.

        **Resultado diferente do esperado**

        Verifique se os arquivos utilizados pertencem ao mesmo
        período de referência e se estão atualizados.

        **Erro durante a exportação**

        Confira se o processamento foi concluído e tente realizar
        o download novamente.
        """
                ),
                (
                    "10. Boas práticas",
                    """
        Para garantir maior confiabilidade nos resultados:

        - Utilize bases atualizadas.
        - Preserve os arquivos originais.
        - Confira os arquivos antes da importação.
        - Evite alterações manuais nos cabeçalhos.
        - Mantenha os arquivos organizados por período.
        - Confira os quantitativos após o processamento.
        - Registre os resultados para futuras conferências.

        A qualidade dos resultados depende diretamente da
        consistência das informações presentes nas bases de origem.
        """
                ),
            ],
        },

        
        "sirc": {
            "titulo": "📂 Integração SIRC",
            "descricao": (
                "Aprenda a preparar as bases, realizar o processamento "
                "e gerar arquivos JSON destinados à integração com o SIRC."
            ),
            "conteudos": [
                (
                    "1. Conhecendo o módulo",
                    """
        O módulo Integração SIRC foi desenvolvido para automatizar
        o tratamento de arquivos contendo informações de beneficiários
        e organizar os registros em arquivos JSON.

        O sistema realiza a leitura das bases, identifica os campos
        necessários, padroniza informações e separa os registros
        conforme as categorias de processamento.

        Os arquivos gerados são organizados em lotes para facilitar
        sua utilização nas etapas posteriores de integração.
        """
                ),
                (
                    "2. Categorias de processamento",
                    """
        O módulo contempla diferentes categorias de registros.

        **Inativos**

        - Inativos Civis;
        - Inativos Militares RP;
        - Inativos Militares SEPM;
        - Inativos Militares SEDEC.

        **Pensionistas**

        - Pensionistas;
        - Pensão Especial SEPM;
        - Pensão Especial SEDEC.

        As categorias disponíveis dependem do tipo de arquivo
        e da opção de processamento selecionada.
        """
                ),
                (
                    "3. Preparação dos arquivos",
                    """
        Antes de importar os arquivos:

        1. Obtenha os relatórios nas respectivas bases de origem.
        2. Confira se os dados estão completos.
        3. Verifique os nomes das colunas.
        4. Confira a existência das informações de identificação.
        5. Certifique-se de que o arquivo está íntegro.

        O módulo utiliza arquivos CSV.

        Os cabeçalhos precisam permitir a identificação de campos
        como:

        - Nome do beneficiário;
        - CPF;
        - Data de nascimento;
        - Nome da mãe;
        - Nome do pai.

        Dependendo da categoria, também são utilizadas informações
        de secretaria, empresa ou órgão e data de aposentadoria.
        """
                ),
                (
                    "4. Como importar os arquivos",
                    """
        Para realizar a importação:

        1. Acesse Integração SIRC pelo menu lateral.
        2. Localize a área de seleção do arquivo.
        3. Escolha o tipo de processamento desejado.
        4. Selecione o arquivo CSV correspondente.
        5. Confira se o arquivo selecionado pertence à categoria correta.
        6. Prossiga com o processamento conforme as opções da tela.

        O sistema realiza a leitura dos arquivos em partes,
        permitindo trabalhar com bases de grande volume.
        """
                ),
                (
                    "5. Processamento de inativos",
                    """
        Ao selecionar o processamento de inativos, o sistema
        organiza os registros em categorias.

        **Inativos Civis**

        Os registros são direcionados à base de inativos civis.

        **Inativos Militares**

        O sistema verifica as informações de aposentadoria
        e secretaria para realizar a classificação.

        Conforme as regras implementadas:

        - Registros com data de aposentadoria anterior a
        01/01/2022 são direcionados para Inativos Militares RP.
        - Os demais registros podem ser classificados como SEPM
        ou SEDEC, conforme a informação da secretaria.

        A classificação depende das informações disponíveis
        no arquivo de origem.
        """
                ),
                (
                    "6. Processamento de pensionistas",
                    """
        O processamento de pensionistas possui duas possibilidades.

        **Pensionistas**

        Os registros são organizados na categoria geral
        de pensionistas.

        **Pensão Especial**

        O sistema verifica as informações de secretaria ou empresa
        do instituidor para identificar os registros vinculados a:

        - SEPM;
        - SEDEC.

        A classificação utiliza as informações presentes
        no arquivo importado.
        """
                ),
                (
                    "7. Padronização dos registros",
                    """
        Durante o processamento, o sistema realiza o tratamento
        das informações necessárias à geração dos arquivos.

        Entre os procedimentos realizados estão:

        **CPF**

        - Remoção de caracteres não numéricos;
        - Padronização para 11 dígitos;
        - Preservação do formato esperado.

        **Nome**

        Os campos de nome são limitados a 100 caracteres.

        **Data de nascimento**

        As datas reconhecidas são convertidas para o formato
        DD/MM/AAAA.

        **Informações complementares**

        São organizados os campos referentes a nome da mãe,
        nome do pai e demais informações previstas na estrutura
        do arquivo JSON.
        """
                ),
                (
                    "8. Remoção de registros duplicados",
                    """
        Após a organização dos registros, o sistema realiza
        a deduplicação de cada categoria.

        O CPF é utilizado como referência para identificar
        registros repetidos.

        Quando existem registros com o mesmo CPF dentro da
        mesma categoria, o sistema mantém a primeira ocorrência
        encontrada.

        A deduplicação é realizada individualmente para cada
        base de destino.
        """
                ),
                (
                    "9. Geração dos arquivos JSON",
                    """
        Após o processamento e a deduplicação, os registros
        são organizados em arquivos JSON.

        Os arquivos são separados por categoria.

        Cada registro possui campos como:

        - nome;
        - dtNasc;
        - cpf;
        - codIbgeMuniNasc;
        - nmFil1;
        - nmFil2;
        - tipoDoc;
        - nuDoc.

        Os campos sem informação disponível são preenchidos
        com valores vazios.

        Os arquivos seguem a estrutura definida na implementação
        do módulo.
        """
                ),
                (
                    "10. Organização dos lotes",
                    """
        Para facilitar o tratamento de grandes volumes de dados,
        o sistema divide os registros em lotes.

        Na implementação atual, cada lote pode conter até
        320.000 registros.

        Os arquivos são gerados com identificação sequencial,
        seguindo o padrão:

        - nome_da_base_lote_1.json;
        - nome_da_base_lote_2.json;
        - nome_da_base_lote_3.json.

        A quantidade de arquivos depende do volume de registros
        encontrados em cada categoria.
        """
                ),
                (
                    "11. Conferência dos resultados",
                    """
        Após a conclusão do processamento, o sistema apresenta
        um resumo das bases geradas.

        As informações podem incluir:

        - Nome da categoria processada;
        - Quantidade de registros únicos;
        - Quantidade de lotes gerados;
        - Relação dos arquivos produzidos.

        Confira os quantitativos apresentados e verifique
        se os arquivos foram gerados corretamente.
        """
                ),
                (
                    "12. Problemas frequentes",
                    """
        **Arquivo não reconhecido**

        Confira se o arquivo está no formato CSV.

        **Erro na leitura do arquivo**

        Verifique o separador utilizado e a estrutura das colunas.

        **CPF não identificado**

        Confira se a coluna CPF existe e se os dados estão
        preenchidos corretamente.

        **Registros classificados incorretamente**

        Confira as informações de secretaria, empresa e data
        de aposentadoria presentes na base de origem.

        **Nenhum arquivo JSON gerado**

        Verifique se existem registros válidos no arquivo importado.

        **Quantidade de registros diferente da origem**

        Considere que o sistema remove registros duplicados
        por CPF dentro de cada categoria.
        """
                ),
                (
                    "13. Boas práticas",
                    """
        Para garantir maior confiabilidade:

        - Utilize arquivos atualizados.
        - Preserve os arquivos CSV originais.
        - Confira os cabeçalhos antes da importação.
        - Verifique os CPFs e as datas.
        - Confira a classificação das categorias.
        - Verifique os quantitativos após o processamento.
        - Preserve os arquivos JSON gerados.
        - Mantenha uma cópia dos resultados para conferência.

        Antes de utilizar os arquivos gerados em qualquer
        integração posterior, confira se estão de acordo com
        o layout e os requisitos técnicos vigentes do SIRC.
        """
                ),
            ],
        },

        
        "arquivos": {
            "titulo": "📁 Arquivos e importações",
            "descricao": (
                "Aprenda a preparar, selecionar e importar os arquivos "
                "utilizados nos módulos do sistema."
            ),
            "conteudos": [
                (
                    "1. Conhecendo os arquivos utilizados",
                    """
        O sistema utiliza arquivos de diferentes bases de dados para
        realizar cruzamentos e processamentos.

        **Cruzamento Previdenciário**

        São utilizados arquivos provenientes das bases:
        - SICOPREV;
        - CADPREV;
        - SIGRH – Inativos Civis;
        - SIGRH – Inativos Militares;
        - SIGRH – Pensionistas;
        - SIGRH – Pensão Concedida.

        **Integração SIRC**

        São utilizados arquivos contendo informações de:
        - Inativos;
        - Pensionistas;
        - Pensão Especial.

        A relação exata de arquivos depende do processamento selecionado.
        """
                ),
                (
                    "2. Formatos de arquivos aceitos",
                    """
        Os formatos utilizados variam conforme o módulo.

        **Cruzamento Previdenciário**
        - Excel: XLS;
        - Excel: XLSX;
        - CSV.

        **Integração SIRC**
        - CSV.

        Antes de importar, confira se o arquivo corresponde à base
        esperada pelo módulo.
        """
                ),
                (
                    "3. Como preparar os arquivos",
                    """
        Antes de realizar a importação:

        1. Gere ou obtenha os relatórios diretamente das bases de origem.
        2. Confira se o arquivo contém os dados esperados.
        3. Verifique se os cabeçalhos das colunas estão preservados.
        4. Confira se os campos de identificação estão preenchidos.
        5. Evite alterar manualmente a estrutura original dos relatórios.
        6. Certifique-se de que o arquivo não esteja corrompido.

        **Atenção:** alterações nos nomes das colunas podem impedir
        que o sistema identifique corretamente os campos necessários.
        """
                ),
                (
                    "4. Cuidados com os arquivos CSV",
                    """
        Arquivos CSV podem utilizar diferentes configurações de
        separação e codificação.

        Observe os seguintes pontos:

        - Separador de colunas: ponto e vírgula (;) ou barra vertical (|),
        conforme o arquivo de origem.
        - Codificação: preserve a codificação original do relatório.
        - Cabeçalho: mantenha a primeira linha com os nomes das colunas.
        - Dados: confira se as informações não foram deslocadas
        entre as colunas.

        Evite abrir e salvar arquivos CSV em programas que possam
        alterar automaticamente CPFs, datas ou outros campos.
        """
                ),
                (
                    "5. Cuidados com o CPF",
                    """
        O CPF é uma das principais informações utilizadas nos
        cruzamentos previdenciários.

        O sistema realiza a padronização dos CPFs para o formato
        de 11 dígitos, removendo caracteres não numéricos e
        completando zeros à esquerda quando necessário.

        Antes da importação:
        - Verifique se a coluna de CPF existe no arquivo.
        - Confira se os CPFs estão preenchidos.
        - Evite valores inválidos ou incompletos.
        - Preserve os zeros à esquerda.

        **Importante:** a padronização não corrige um CPF informado
        incorretamente na base de origem.
        """
                ),
                (
                    "6. Como importar os arquivos no sistema",
                    """
        Para realizar a importação:

        1. Acesse o módulo desejado pelo menu lateral.
        2. Localize a área de importação de arquivos.
        3. Selecione o arquivo correspondente a cada base solicitada.
        4. Confira se todos os arquivos obrigatórios foram selecionados.
        5. Verifique se os arquivos correspondem às categorias indicadas.
        6. Após conferir as informações, prossiga com o processamento.

        Aguarde a conclusão da importação e do processamento antes
        de iniciar uma nova operação.
        """
                ),
                (
                    "7. Problemas durante a importação",
                    """
        **Arquivo não reconhecido**
        - Confira se o formato é aceito pelo módulo.
        - Verifique se o arquivo não foi renomeado incorretamente.

        **Colunas não identificadas**
        - Confira os cabeçalhos do arquivo.
        - Evite modificar os nomes originais das colunas.

        **Erro na leitura do CSV**
        - Verifique o separador utilizado.
        - Confira a codificação do arquivo.
        - Verifique se existem linhas com estrutura inconsistente.

        **CPF não identificado**
        - Confira se a coluna de CPF está presente.
        - Verifique se os dados estão preenchidos corretamente.

        **Processamento sem resultados**
        - Confira se os arquivos selecionados correspondem
        às bases esperadas.
        - Verifique a existência dos registros nas bases de origem.
        """
                ),
                (
                    "8. Boas práticas",
                    """
        Para evitar problemas durante os processamentos:

        - Utilize sempre os relatórios atualizados.
        - Mantenha cópias dos arquivos originais.
        - Não altere os cabeçalhos das planilhas.
        - Confira os arquivos antes de iniciar o processamento.
        - Organize os arquivos por competência ou período, quando aplicável.
        - Evite utilizar arquivos incompletos.
        - Preserve os dados originais para eventuais conferências.

        **Recomendação:** mantenha uma pasta organizada com os arquivos
        utilizados em cada processamento.
        """
                ),
            ],
        },

        
        "relatorios": {
            "titulo": "📈 Indicadores e relatórios",
            "descricao": (
                "Aprenda a interpretar os indicadores, analisar os "
                "resultados dos processamentos e exportar relatórios."
            ),
            "conteudos": [
                (
                    "1. Conhecendo os indicadores",
                    """
        Os indicadores apresentam informações resumidas sobre
        os resultados obtidos durante os processamentos.

        Eles permitem visualizar os quantitativos de registros
        identificados nas diferentes bases e categorias.

        Os indicadores auxiliam na análise das informações e
        na identificação de possíveis situações que necessitam
        de verificação.
        """
                ),
                (
                    "2. Indicadores do Cruzamento Previdenciário",
                    """
        No módulo Cruzamento Previdenciário, os resultados
        permitem acompanhar os registros localizados entre
        as bases SICOPREV, CADPREV e SIGRH.

        Os quantitativos podem apresentar informações como:

        - Total de registros processados;
        - Registros identificados por categoria;
        - Quantitativos de registros localizados;
        - Distribuição dos resultados;
        - Valores financeiros associados aos registros.

        A interpretação deve considerar as bases utilizadas
        e as regras de cruzamento implementadas.
        """
                ),
                (
                    "3. Indicadores da Integração SIRC",
                    """
        No módulo Integração SIRC, os indicadores e resumos
        permitem acompanhar os resultados da geração dos arquivos.

        As informações podem incluir:

        - Categoria processada;
        - Quantidade de registros únicos;
        - Quantidade de lotes gerados;
        - Arquivos JSON produzidos.

        Essas informações permitem conferir se os registros
        foram organizados corretamente para cada categoria.
        """
                ),
                (
                    "4. Como interpretar os quantitativos",
                    """
        Os quantitativos representam a quantidade de registros
        identificados em determinada etapa ou categoria.

        É importante observar:

        1. Qual base foi utilizada.
        2. Qual categoria está sendo apresentada.
        3. Qual período de referência corresponde aos dados.
        4. Se houve remoção de registros duplicados.
        5. Se os arquivos utilizados estavam completos.

        **Importante:** quantitativos diferentes entre bases
        não significam necessariamente erro de processamento.
        As bases podem possuir períodos, estruturas e volumes
        de informações distintos.
        """
                ),
                (
                    "5. Entendendo o impacto financeiro",
                    """
        O módulo Cruzamento Previdenciário pode apresentar
        uma estimativa de impacto financeiro com base nos
        valores disponíveis nos registros identificados.

        Esse indicador auxilia na avaliação dos valores
        associados aos registros encontrados.

        A análise deve considerar:

        - Os valores existentes nas bases de origem;
        - A quantidade de registros considerados;
        - A categoria dos beneficiários;
        - A atualização das informações financeiras.

        **Atenção:** a estimativa apresentada é uma informação
        de apoio e não representa, isoladamente, uma confirmação
        de irregularidade ou de economia efetivamente realizada.
        """
                ),
                (
                    "6. Como analisar os gráficos",
                    """
        Os gráficos permitem visualizar os resultados de maneira
        mais intuitiva.

        Observe os seguintes aspectos:

        - Comparação entre categorias;
        - Distribuição dos registros;
        - Concentração dos quantitativos;
        - Diferenças entre os resultados apresentados.

        Utilize os gráficos em conjunto com os quantitativos
        e as planilhas detalhadas para realizar uma análise
        mais completa.
        """
                ),
                (
                    "7. Como exportar os relatórios",
                    """
        Após a conclusão do processamento, os módulos
        disponibilizam arquivos para consulta e análise.

        No Cruzamento Previdenciário, as planilhas resultantes
        podem ser exportadas em formato CSV.

        Para realizar a exportação:

        1. Acesse a área de resultados do módulo.
        2. Identifique a planilha que deseja consultar.
        3. Localize a opção de download.
        4. Clique para baixar o arquivo.
        5. Salve o documento em uma pasta organizada.

        Na Integração SIRC, os arquivos gerados são disponibilizados
        em formato JSON, separados por categoria e lote.
        """
                ),
                (
                    "8. Conferência dos relatórios",
                    """
        Após realizar o download, recomenda-se conferir:

        - Se o arquivo foi baixado corretamente;
        - Se os cabeçalhos estão presentes;
        - Se os registros correspondem à categoria esperada;
        - Se os quantitativos são compatíveis com o resumo
        apresentado pelo sistema;
        - Se os dados estão completos.

        Preserve os arquivos exportados para consultas futuras
        e eventuais conferências administrativas.
        """
                ),
                (
                    "9. Boas práticas de análise",
                    """
        Para utilizar corretamente os indicadores e relatórios:

        - Confira sempre o período das bases utilizadas.
        - Compare informações da mesma referência temporal.
        - Analise os quantitativos por categoria.
        - Não considere um registro localizado como irregular
        sem análise complementar.
        - Preserve os relatórios originais.
        - Registre os resultados relevantes.
        - Utilize os indicadores como apoio à tomada de decisão.

        Os indicadores facilitam a análise, mas não substituem
        a avaliação técnica dos responsáveis.
        """
                ),
            ],
        },

        
        "problemas": {
            "titulo": "⚠️ Perguntas frequentes",
            "descricao": (
                "Encontre respostas para as dúvidas mais comuns "
                "sobre o acesso, a importação de arquivos e os "
                "processamentos do sistema."
            ),
            "conteudos": [
                (
                    "1. Não consigo acessar o sistema. O que fazer?",
                    """
        Confira se o usuário e a senha informados correspondem
        às suas credenciais de rede institucional.

        Verifique também:

        - Se o usuário foi digitado corretamente;
        - Se a senha está atualizada;
        - Se existe conexão com a rede institucional;
        - Se o serviço de autenticação está disponível.

        Caso o problema persista, entre em contato com o suporte
        responsável pela infraestrutura de rede.
        """
                ),
                (
                    "2. Esqueci minha senha. Como recuperar?",
                    """
        O sistema utiliza as credenciais de rede institucional.

        A recuperação ou alteração de senha deve ser realizada
        pelos procedimentos oficiais de suporte de TI
        do Rioprevidência.

        A Central de Ajuda não realiza a alteração de senhas.
        """
                ),
                (
                    "3. Quais arquivos devo importar no Cruzamento Previdenciário?",
                    """
        O processamento utiliza:

        - Relatório SICOPREV;
        - Relatório CADPREV;
        - SIGRH – Inativos Civis;
        - SIGRH – Inativos Militares;
        - SIGRH – Pensionistas;
        - SIGRH – Pensão Concedida.

        Confira se todos os arquivos obrigatórios foram
        selecionados antes de executar o processamento.
        """
                ),
                (
                    "4. Quais arquivos posso utilizar no sistema?",
                    """
        Os formatos variam conforme o módulo.

        **Cruzamento Previdenciário:**
        - XLS;
        - XLSX;
        - CSV.

        **Integração SIRC:**
        - CSV.

        Confira sempre o formato solicitado na tela de importação.
        """
                ),
                (
                    "5. Posso alterar os arquivos antes de importar?",
                    """
        Recomenda-se preservar a estrutura original dos relatórios.

        Alterações nos nomes das colunas, nos tipos de dados
        ou na organização das informações podem comprometer
        a leitura dos arquivos.

        Caso seja necessário realizar ajustes, mantenha uma
        cópia do arquivo original.
        """
                ),
                (
                    "6. O sistema não reconhece uma coluna. O que fazer?",
                    """
        Verifique se o cabeçalho da coluna foi alterado.

        O sistema utiliza nomes específicos de campos para
        identificar as informações necessárias.

        Confira se:

        - A coluna existe no arquivo;
        - O nome do cabeçalho está correto;
        - Não existem espaços ou caracteres inesperados;
        - O arquivo corresponde à base selecionada.
        """
                ),
                (
                    "7. Por que alguns CPFs não são encontrados?",
                    """
        O sistema utiliza o CPF como principal chave de
        identificação nos cruzamentos.

        Confira se:

        - O CPF está preenchido;
        - O número está correto;
        - O registro existe nas bases utilizadas;
        - As bases correspondem ao período esperado.

        A padronização do CPF não corrige informações
        incorretas na origem.
        """
                ),
                (
                    "8. Por que o resultado apresenta menos registros que a base original?",
                    """
        Alguns processamentos realizam procedimentos de
        padronização e remoção de registros duplicados.

        Na Integração SIRC, por exemplo, registros com o mesmo
        CPF são deduplicados individualmente em cada categoria.

        Por isso, a quantidade final pode ser diferente
        da quantidade original do arquivo.
        """
                ),
                (
                    "9. O processamento está demorando. Isso é normal?",
                    """
        O tempo de processamento depende de fatores como:

        - Volume de registros;
        - Tamanho dos arquivos;
        - Quantidade de bases selecionadas;
        - Capacidade de processamento do servidor.

        Bases maiores podem exigir mais tempo para leitura,
        tratamento e processamento.

        Evite iniciar operações repetidas enquanto
        o processamento estiver em andamento.
        """
                ),
                (
                    "10. Onde encontro os resultados do processamento?",
                    """
        Após a conclusão da operação, os resultados são
        apresentados na área correspondente ao módulo utilizado.

        No Cruzamento Previdenciário, consulte os indicadores
        e as planilhas resultantes.

        Na Integração SIRC, consulte o resumo das categorias
        e os arquivos JSON gerados.
        """
                ),
                (
                    "11. Como faço para baixar os resultados?",
                    """
        No Cruzamento Previdenciário, localize as opções
        de download das planilhas na área de resultados.

        Na Integração SIRC, consulte os arquivos JSON
        produzidos pelo processamento.

        Verifique se o processamento foi concluído antes
        de realizar o download.
        """
                ),
                (
                    "12. Por que não foi gerado nenhum arquivo JSON?",
                    """
        Confira se:

        - O arquivo CSV foi importado corretamente;
        - Os cabeçalhos foram identificados;
        - Existem registros válidos no arquivo;
        - Os CPFs ou nomes possuem informações utilizáveis;
        - A categoria selecionada corresponde ao arquivo.

        Se o problema persistir, verifique a mensagem
        apresentada durante o processamento.
        """
                ),
                (
                    "13. O que significa registro duplicado?",
                    """
        Um registro duplicado ocorre quando mais de uma
        ocorrência possui o mesmo CPF dentro da categoria
        que está sendo processada.

        Na Integração SIRC, o sistema mantém a primeira
        ocorrência identificada e desconsidera as demais
        duplicidades dentro daquela categoria.
        """
                ),
                (
                    "14. Posso executar novamente um processamento?",
                    """
        Sim. Antes de iniciar uma nova operação, confira
        se os arquivos utilizados estão corretos e atualizados.

        Recomenda-se preservar os resultados anteriores
        para possibilitar comparações e conferências.
        """
                ),
                (
                    "15. O que fazer quando ocorre um erro inesperado?",
                    """
        Se ocorrer um erro durante a utilização:

        1. Anote a mensagem apresentada pelo sistema.
        2. Identifique o módulo utilizado.
        3. Confira quais arquivos estavam sendo processados.
        4. Verifique se os arquivos estão íntegros.
        5. Registre o momento em que o erro ocorreu.

        Se o problema persistir, encaminhe as informações
        ao responsável pelo suporte técnico.

        Evite compartilhar arquivos contendo dados pessoais
        por canais não autorizados.
        """
                ),
                (
                    "16. Como obter suporte?",
                    """
        Caso não encontre a resposta para sua dúvida
        nesta Central de Ajuda, procure o responsável
        pelo suporte do sistema.

        Ao solicitar atendimento, informe:

        - Seu módulo de utilização;
        - A operação que estava realizando;
        - A mensagem de erro apresentada;
        - O momento em que o problema ocorreu.

        Não encaminhe senhas ou informações pessoais
        desnecessárias na solicitação de suporte.
        """
                ),
            ],
        },

    }

    # PESQUISA DE CONTEÚDO

    if st.session_state.termo_pesquisa_ajuda:
        termo = st.session_state.termo_pesquisa_ajuda.casefold()
        resultados = []

        for chave, topico in topicos.items():
            for titulo, descricao in topico["conteudos"]:
                if (
                    termo in titulo.casefold()
                    or termo in descricao.casefold()
                    or termo in topico["titulo"].casefold()
                ):
                    resultados.append(
                        (topico["titulo"], titulo, descricao, chave)
                    )

        st.divider()
        st.subheader("🔎 Resultados da pesquisa")

        
        if resultados:
            for categoria, titulo, descricao, chave in resultados:
                with st.container(border=True):
                    st.caption(categoria)
                    st.markdown(f"**{titulo}**")
                    st.markdown(descricao)
        else:
            st.info(
                "Nenhum conteúdo encontrado. "
                "Tente pesquisar com outras palavras."
            )

    # EXIBIÇÃO DO TÓPICO SELECIONADO

    topico_selecionado = st.session_state.get(
        "ajuda_topico"
    )

    if topico_selecionado in topicos:

        topico = topicos[topico_selecionado]

        st.divider()

        st.markdown(f"## {topico['titulo']}")
        st.caption(topico["descricao"])

        if st.button(
            "← Voltar aos conteúdos",
            key="ajuda_voltar",
        ):
            st.session_state.ajuda_topico = None
            st.rerun()

        for titulo, descricao in topico["conteudos"]:
            with st.expander(titulo):
                st.write(descricao)
   