"""
UC001 - Manter produtos

Objetivo: Permitir que o cliente possa cadastrar, alterar, excluir e consultar produtos.

Requisitos:
- RF001
- RF008

Ator:
- Cliente

Testes funcionais automatizados gerados a partir de `UCS001-manter-produtos.py`
utilizando Selenium WebDriver e Faker (TDD / pré-implementação).

Nota sobre seletores e rotas:
    Como a aplicação web alvo ainda está em especificação (TDD), as URLs e os
    seletores HTML seguem a convenção padrão de formulários Django (`id_<campo>`),
    alinhados aos wireframes em `specs/design/view-wireframe/`. Ajuste o dicionário
    `LOCATORS` caso o frontend utilize identificadores diferentes.
"""

import os
import unittest
from datetime import timedelta

from faker import Faker
from selenium import webdriver
from selenium.common.exceptions import NoAlertPresentException, NoSuchElementException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

BASE_URL = os.getenv("APP_BASE_URL", "http://localhost:8000").rstrip("/")
BROWSER = os.getenv("SELENIUM_BROWSER", "firefox").lower()
HEADLESS = os.getenv("SELENIUM_HEADLESS", "true").lower() in ("1", "true", "yes")
WAIT_TIMEOUT = int(os.getenv("SELENIUM_TIMEOUT", "10"))

# Mapeamento centralizado de rotas e seletores baseados na especificação e nos wireframes.
ROUTES = {
    "cadastrar": f"{BASE_URL}/produtos/cadastrar/",
    "listar": f"{BASE_URL}/produtos/",
}

LOCATORS = {
    # Navegação / Menus
    "menu_consultar": (By.LINK_TEXT, "Consultar"),
    "menu_listar": (By.LINK_TEXT, "Listar produtos"),
    "menu_novo": (By.LINK_TEXT, "Novo"),
    # Título e mensagens
    "page_heading": (By.CSS_SELECTOR, "h1, h2"),
    "success_message": (By.CSS_SELECTOR, ".alert-success, .messages .success, [role='status']"),
    "validation_error": (By.CSS_SELECTOR, ".errorlist, .invalid-feedback, .alert-danger, [role='alert']"),
    # Campos do formulário de produto
    "nome": (By.ID, "id_nome"),
    "data_compra": (By.ID, "id_data_compra"),
    "segmento": (By.ID, "id_segmento"),
    "marca": (By.ID, "id_marca"),
    "modelo": (By.ID, "id_modelo"),
    "local_compra": (By.ID, "id_local_compra"),
    "valor_pago": (By.ID, "id_valor_pago"),
    "modo_compra": (By.ID, "id_modo_compra"),
    # Seção / Listagem de garantias (suporta múltiplas linhas via CSS)
    "garantias_container": (By.ID, "garantias-lista"),
    "garantia_vencimento": (By.CSS_SELECTOR, "[name$='data_vencimento']"),
    "garantia_tipo": (By.CSS_SELECTOR, "[name$='tipo']"),
    "garantia_valor": (By.CSS_SELECTOR, "[name$='valor']"),
    "btn_adicionar_garantia": (By.XPATH, "//button[contains(., 'Adicionar')]"),
    # Botões de ação do formulário
    "btn_salvar": (By.XPATH, "//button[contains(., 'Salvar')] | //input[@type='submit' and @value='Salvar']"),
    "btn_cancelar": (By.XPATH, "//button[contains(., 'Cancelar')] | //a[contains(., 'Cancelar')]"),
    # Listagem e busca [A1][A2][A3]
    "busca_nome": (By.ID, "id_busca_nome"),
    "btn_pesquisar": (By.XPATH, "//button[contains(., 'Pesquisar')] | //input[@type='submit' and @value='Pesquisar']"),
    "lista_produtos": (By.CSS_SELECTOR, "table, #lista-produtos, ul.produtos"),
    "btn_editar": (By.XPATH, "//button[contains(., 'Editar')] | //a[contains(., 'Editar')]"),
    "btn_excluir": (By.XPATH, "//button[contains(., 'Excluir')] | //a[contains(., 'Excluir')]"),
    "modal_confirmar_exclusao": (By.XPATH, "//button[contains(., 'Sim') or contains(., 'Confirmar')]"),
}


def build_driver() -> webdriver.Remote:
    """Inicializa o WebDriver configurado (Firefox por padrão ou Chrome)."""
    if BROWSER == "chrome":
        options = webdriver.ChromeOptions()
        if HEADLESS:
            options.add_argument("--headless=new")
        return webdriver.Chrome(options=options)

    options = webdriver.FirefoxOptions()
    if HEADLESS:
        options.add_argument("-headless")
    return webdriver.Firefox(options=options)


class ManterProdutosFunctionalTest(unittest.TestCase):
    """Testes funcionais do caso de uso UC001 - Manter produtos."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.fake = Faker("pt_BR")

    def setUp(self) -> None:
        self.driver = build_driver()
        self.wait = WebDriverWait(self.driver, WAIT_TIMEOUT)

    def tearDown(self) -> None:
        self.driver.quit()

    # ------------------------------------------------------------------
    # Geradores de massa de teste com Faker
    # ------------------------------------------------------------------

    def _gerar_dados_produto(self) -> dict:
        """Gera dados aleatórios e válidos de produto e garantias via Faker."""
        data_compra = self.fake.date_between(start_date="-2y", end_date="today")
        vencimento_original = data_compra + timedelta(days=365)
        vencimento_estendida = data_compra + timedelta(days=730)

        # Sufixo curto garante unicidade para buscas e verificações em lista
        sufixo = self.fake.bothify(text="??-####").upper()
        nome_produto = f"{self.fake.word().capitalize()} {self.fake.word().capitalize()} {sufixo}"

        return {
            "nome": nome_produto,
            "data_compra": data_compra.strftime("%d/%m/%Y"),
            "segmento": self.fake.random_element(["Eletrônicos", "Informática", "Eletrodomésticos", "Móveis"]),
            "marca": self.fake.company(),
            "modelo": self.fake.bothify(text="MOD-??-###").upper(),
            "local_compra": self.fake.company(),
            "valor_pago": f"{self.fake.pyfloat(min_value=50, max_value=9500, right_digits=2):.2f}".replace(".", ","),
            "modo_compra": self.fake.random_element(["Online", "Loja física"]),
            "garantia_original": {
                "data_vencimento": vencimento_original.strftime("%d/%m/%Y"),
                "tipo": "original",
                "valor": "0,00",
            },
            "garantia_estendida": {
                "data_vencimento": vencimento_estendida.strftime("%d/%m/%Y"),
                "tipo": "estendida",
                "valor": f"{self.fake.pyfloat(min_value=30, max_value=800, right_digits=2):.2f}".replace(".", ","),
            },
        }

    # ------------------------------------------------------------------
    # Helpers de interação com a interface (Selenium)
    # ------------------------------------------------------------------

    def _find(self, key: str):
        return self.wait.until(EC.presence_of_element_located(LOCATORS[key]))

    def _click(self, key: str) -> None:
        element = self.wait.until(EC.element_to_be_clickable(LOCATORS[key]))
        element.click()

    def _fill_text(self, element, value: str) -> None:
        element.clear()
        element.send_keys(value)

    def _select_by_visible_or_value(self, element, value: str) -> None:
        if element.tag_name.lower() == "select":
            select = Select(element)
            try:
                select.select_by_visible_text(value)
            except NoSuchElementException:
                for option in select.options:
                    if value.lower() in option.text.lower() or value.lower() in (option.get_attribute("value") or "").lower():
                        select.select_by_visible_text(option.text)
                        return
                raise
        else:
            self._fill_text(element, value)

    def _acessar_pagina_cadastro(self) -> None:
        self.driver.get(ROUTES["cadastrar"])
        self._find("nome")

    def _verificar_titulo_e_campos_cadastro(self) -> None:
        titulo_pagina = self.driver.title or self._find("page_heading").text
        self.assertIn("Cadastro de produtos", titulo_pagina)

        campos_esperados = (
            "nome",
            "data_compra",
            "segmento",
            "marca",
            "modelo",
            "local_compra",
            "valor_pago",
            "modo_compra",
            "garantias_container",
            "garantia_vencimento",
            "garantia_tipo",
            "garantia_valor",
            "btn_salvar",
            "btn_cancelar",
        )
        for campo in campos_esperados:
            element = self._find(campo)
            self.assertTrue(element.is_displayed(), f"Campo '{campo}' não está visível.")

    def _preencher_dados_produto(self, dados: dict) -> None:
        self._fill_text(self._find("nome"), dados["nome"])
        self._fill_text(self._find("data_compra"), dados["data_compra"])
        self._select_by_visible_or_value(self._find("segmento"), dados["segmento"])
        self._fill_text(self._find("marca"), dados["marca"])
        self._fill_text(self._find("modelo"), dados["modelo"])
        self._fill_text(self._find("local_compra"), dados["local_compra"])
        self._fill_text(self._find("valor_pago"), dados["valor_pago"])
        self._select_by_visible_or_value(self._find("modo_compra"), dados["modo_compra"])

    def _preencher_garantia(self, garantia: dict, indice: int = 0, incluir_valor: bool = True) -> None:
        vencimentos = self.driver.find_elements(*LOCATORS["garantia_vencimento"])
        tipos = self.driver.find_elements(*LOCATORS["garantia_tipo"])
        valores = self.driver.find_elements(*LOCATORS["garantia_valor"])

        self.assertGreater(len(vencimentos), indice, f"Linha de garantia {indice} não encontrada.")
        self._fill_text(vencimentos[indice], garantia["data_vencimento"])
        self._select_by_visible_or_value(tipos[indice], garantia["tipo"])
        if incluir_valor and garantia.get("valor") is not None:
            self._fill_text(valores[indice], garantia["valor"])
        else:
            valores[indice].clear()

    def _cadastrar_produto_completo(self, dados: dict, incluir_valor_garantia: bool = True) -> None:
        self._acessar_pagina_cadastro()
        self._preencher_dados_produto(dados)
        self._preencher_garantia(dados["garantia_original"], indice=0, incluir_valor=incluir_valor_garantia)
        self._click("btn_salvar")
        self._find("success_message")

    def _acessar_listagem_e_buscar(self, nome_produto: str) -> None:
        self.driver.get(ROUTES["listar"])
        campo_busca = self._find("busca_nome")
        self._fill_text(campo_busca, nome_produto)
        self._click("btn_pesquisar")

    def _confirmar_exclusao(self) -> None:
        try:
            alert = self.wait.until(EC.alert_is_present())
            alert.accept()
            return
        except (TimeoutException, NoAlertPresentException):
            pass
        self._click("modal_confirmar_exclusao")

    # ------------------------------------------------------------------
    # Casos de teste (UC001)
    # ------------------------------------------------------------------

    def test_fp_cadastrar_produto_e_consultar_na_listagem(self) -> None:
        """🟢 [FP] - FLUXO PRINCIPAL: Cadastro completo com garantia original e consulta na listagem."""
        dados = self._gerar_dados_produto()

        # O ator acessa a página de cadastro de produtos. Ele verifica que o
        # título da página é "Cadastro de produtos" e observa todos os campos e opções.
        self._acessar_pagina_cadastro()
        self._verificar_titulo_e_campos_cadastro()

        # O ator preenche os campos com os dados do produto e a garantia 'original'.
        self._preencher_dados_produto(dados)
        self._preencher_garantia(dados["garantia_original"], indice=0)

        # Ao concluir o cadastro, ele seleciona a opção "Salvar".
        self._click("btn_salvar")

        # O sistema exibe a página de cadastro de produtos novamente e exibe uma mensagem de sucesso.
        mensagem = self._find("success_message")
        self.assertTrue(mensagem.is_displayed())
        self.assertIn("Cadastro de produtos", self.driver.title or self._find("page_heading").text)

        # O ator seleciona 'Consultar' no menu.
        self._click("menu_consultar")

        # O sistema exibe a página de listagem de produtos e o produto cadastrado está na lista.
        listagem = self._find("lista_produtos")
        self.assertIn(dados["nome"], listagem.text)

    def test_a1_buscar_produto(self) -> None:
        """🟠 [A1] - BUSCAR PRODUTO: Pesquisa por nome na página de listagem."""
        dados = self._gerar_dados_produto()
        self._cadastrar_produto_completo(dados)

        # Ele acessa a página "Listar produto", digita o nome do produto e seleciona 'Pesquisar'.
        self._acessar_listagem_e_buscar(dados["nome"])

        # O sistema exibe todos os produtos que correspondem aos termos digitados.
        listagem = self._find("lista_produtos")
        self.assertIn(dados["nome"], listagem.text)

    def test_a2_editar_produto(self) -> None:
        """🟠 [A2] - EDITAR PRODUTO: Busca, edição do nome do produto e conferência na listagem."""
        dados = self._gerar_dados_produto()
        self._cadastrar_produto_completo(dados)

        # O ator executa [A1].
        self._acessar_listagem_e_buscar(dados["nome"])

        # O ator seleciona o produto na lista e clica no botão para editar o produto.
        linha = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, f"//*[contains(text(), '{dados['nome']}')]"))
        )
        linha.click()
        self._click("btn_editar")

        # Sistema exibe a página de edição com os campos preenchidos com os dados do produto.
        campo_nome = self._find("nome")
        self.assertEqual(campo_nome.get_attribute("value"), dados["nome"])

        # O ator altera o nome do produto e clica no botão para salvar os dados.
        novo_nome = f"{dados['nome']} Editado {self.fake.bothify('###')}"
        self._fill_text(campo_nome, novo_nome)
        self._click("btn_salvar")

        # O ator seleciona 'Listar produtos' no menu e verifica o produto atualizado na lista.
        self._click("menu_listar")
        listagem = self._find("lista_produtos")
        self.assertIn(novo_nome, listagem.text)

    def test_a3_excluir_produto(self) -> None:
        """🟠 [A3] - EXCLUIR PRODUTO: Busca, confirmação de exclusão e verificação de remoção."""
        dados = self._gerar_dados_produto()
        self._cadastrar_produto_completo(dados)

        # O ator decide excluir o produto e executa [A1].
        self._acessar_listagem_e_buscar(dados["nome"])

        # Ele visualiza o produto e seleciona a opção 'Excluir'.
        linha = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, f"//*[contains(text(), '{dados['nome']}')]"))
        )
        linha.click()
        self._click("btn_excluir")

        # O sistema pergunta se o usuário realmente deseja excluir o produto e o ator confirma.
        self._confirmar_exclusao()

        # O ator seleciona 'Listar produtos' no menu e verifica que o produto não está na lista.
        self._click("menu_listar")
        listagem = self._find("lista_produtos")
        self.assertNotIn(dados["nome"], listagem.text)

    def test_a4_adicionar_garantia_estendida(self) -> None:
        """🟠 [A4] - ADICIONAR GARANTIA: Inclusão de uma segunda garantia do tipo 'estendida'."""
        dados = self._gerar_dados_produto()

        self._acessar_pagina_cadastro()
        self._preencher_dados_produto(dados)
        self._preencher_garantia(dados["garantia_original"], indice=0)

        # O ator verifica que existe um botão para adicionar garantia e o seleciona.
        qtd_antes = len(self.driver.find_elements(*LOCATORS["garantia_tipo"]))
        self._click("btn_adicionar_garantia")

        # O sistema exibe novos campos para adicionar a garantia.
        self.wait.until(lambda d: len(d.find_elements(*LOCATORS["garantia_tipo"])) > qtd_antes)

        # O ator preenche valor, tipo 'estendida' e data de vencimento da nova garantia.
        self._preencher_garantia(dados["garantia_estendida"], indice=qtd_antes)
        self._click("btn_salvar")

        mensagem = self._find("success_message")
        self.assertTrue(mensagem.is_displayed())

    def test_rn1_campos_obrigatorios_nao_devem_salvar_em_branco(self) -> None:
        """🟣 [RN1] - VALIDAÇÃO DOS CAMPOS: Impede envio com campos obrigatórios vazios."""
        self._acessar_pagina_cadastro()
        self._click("btn_salvar")

        # O sistema deve exibir erro de validação (HTML5 ou mensagem no servidor) e não concluir o cadastro.
        erros = self.driver.find_elements(*LOCATORS["validation_error"])
        campo_invalido = self.driver.execute_script(
            "return document.querySelector('input:invalid, select:invalid') !== null;"
        )
        self.assertTrue(bool(erros) or bool(campo_invalido), "Nenhuma validação de campo obrigatório foi acionada.")

    def test_rn1_valor_garantia_e_opcional(self) -> None:
        """🟣 [RN1] - VALIDAÇÃO DOS CAMPOS: Permite salvar quando apenas 'valor da garantia' está em branco."""
        dados = self._gerar_dados_produto()
        self._cadastrar_produto_completo(dados, incluir_valor_garantia=False)

        mensagem = self._find("success_message")
        self.assertTrue(mensagem.is_displayed())


if __name__ == "__main__":
    unittest.main()
