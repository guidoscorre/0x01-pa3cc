import sys
import time
from pathlib import Path

# A gente vai fazer com objetos da classe Trecho, e mais facil colocar o alagado
class Trecho:
    def __init__(self, origem, destino, tempo):
        self.origem = origem
        self.destino = destino
        self.tempo = tempo
        self.alagado = False

class TabelaHash:
    def __init__(self):
        self.capacidade = 16
        self.chaves = [None] * self.capacidade 
        self.valores = [-1] * self.capacidade
        self.quantidade = 0

    def calcular_hash(self, codigo):
        valor = 2166136261

        for caractere in codigo:
            valor = ((valor ^ ord(caractere)) * 16777619) & 0xFFFFFFFF

        return valor % self.capacidade

    def localizar(self, codigo):
        posicao = self.calcular_hash(codigo)

        while (self.chaves[posicao] is not None and self.chaves[posicao] != codigo):
            posicao = (posicao + 1) % self.capacidade

        return posicao

    def buscar (self, codigo):
        posicao = self.localizar(codigo)

        if self.chaves[posicao] is None:
            return -1

        return self.valores[posicao]

    def inserir(self, codigo, indice):
        if  (self.quantidade + 1) * 10 > self.capacidade * 7:
            self.redimensionar()

        posicao = self.localizar(codigo)

        if self.chaves[posicao] is None:
            self.quantidade += 1


        self.chaves[posicao] = codigo
        self.valores[posicao] = indice

    def redimensionar(self):
        chaves_antigas = self.chaves
        valores_antigos = self.valores

        self.capacidade *= 2
        self.chaves = [None] * self.capacidade
        self.valores = [-1] * self.capacidade
        self.quantidade = 0

        for i in range(len(chaves_antigas)):
            if chaves_antigas[i] is not None:
                self.inserir(chaves_antigas[i], valores_antigos[i])

pontos = [] # Guarda vertice
e_ubs = [] # Guarda vertice
trechos: list[Trecho] = [] # Ele que guarda as arestas. # Vscode n reconheceu, entao coloquei o list.
# A gente vai fazer uma lista de arestas primeiro e depois adapta para uma lista de adjascencia, que fica mais facil de adaptar na proxima semana.

indices = TabelaHash()
adjacencias = []

# Funcoes que mexem nas listas (vamos adicionar depois)
def adicionar_ponto(codigo, ubs):
    if buscar_indice(codigo) != -1:
        return "DUPLICADO"
    
    indice = len(pontos)

    pontos.append(codigo)    
    indices.inserir(codigo, indice)
    adjacencias.append([])
    if ubs:
        e_ubs.append(codigo)

    return "OK"

def buscar_trecho(a, b):
    indice_a = buscar_indice(a)
    indice_b = buscar_indice(b)

    if indice_a == -1 or indice_b == -1:
        return None

    for vizinho, trecho in adjacencias[indice_a]:
        if vizinho == indice_b:
            return trecho

    return None
    
def adicionar_trecho(a, b, tempo):
    indice_a = buscar_indice(a)
    indice_b = buscar_indice(b)

    if indice_a == -1 or indice_b == -1:
        return "NAOEXISTE"
    
    if a == b or tempo <= 0:
        return "INVALIDO"

    if buscar_trecho(a, b) is not None:
        return "DUPLICADO"

    novo_trecho = Trecho(a, b, tempo)

    trechos.append(novo_trecho)

    adjacencias[indice_a].append((indice_b, novo_trecho))
    adjacencias[indice_b].append((indice_a, novo_trecho))

    return "OK"

def alagar_trecho(a, b):
    trecho = buscar_trecho(a, b)

    if trecho is None:
        return "NAOEXISTE"

    if trecho.alagado:
        return "JA"

    trecho.alagado = True
    return "OK"


def liberar_trecho(a, b):
    trecho = buscar_trecho(a, b)

    if trecho is None:
        return "NAOEXISTE"

    if not trecho.alagado:
        return "JA"

    trecho.alagado = False
    return "OK"


def buscar_indice(codigo):

    return indices.buscar(codigo) 

def heap_inserir(heap, elemento):
    heap.append(elemento)
    i = len(heap) - 1

    while i > 0:
        pai = (i - 1) // 2

        if heap[pai] <= heap[i]:
            break

        heap[pai], heap[i] = heap[i], heap[pai]
        i = pai


def heap_remover(heap):
    if len(heap) == 0:
        return None

    menor = heap[0]
    ultimo = heap.pop()

    if len(heap) == 0:
        return menor

    heap[0] = ultimo
    i = 0

    while True:
        esquerda = 2 * i + 1
        direita = 2 * i + 2
        menor_indice = i

        if esquerda < len(heap) and heap[esquerda] < heap[menor_indice]:
            menor_indice = esquerda

        if direita < len(heap) and heap[direita] < heap[menor_indice]:
            menor_indice = direita

        if menor_indice == i:
            break

        heap[i], heap[menor_indice] = heap[menor_indice], heap[i]
        i = menor_indice

    return menor



def dijkstra(origem, indice_destino=None):
    n = len(pontos)

    distancias = [float("inf")] * n
    predecessores = [-1] * n

    indice_origem = buscar_indice(origem)

    if indice_origem == -1:
        return distancias, predecessores

    distancias[indice_origem] = 0

    heap = []
    heap_inserir(heap, (0, indice_origem))

    while len(heap) > 0:
        distancia_atual, atual = heap_remover(heap)

        # ignora distancias desatualizadas
        if distancia_atual > distancias[atual]:
            continue
        # encerra ao confirmar a menor distancia ate o destino
        if atual == indice_destino:
            break

        # percorre os vizinhos do vertice atual
        for indice_vizinho, trecho in adjacencias[atual]:

            if trecho.alagado:
                continue

            nova_distancia = distancia_atual + trecho.tempo

            if nova_distancia < distancias[indice_vizinho]:
                distancias[indice_vizinho] = nova_distancia
                predecessores[indice_vizinho] = atual

                heap_inserir(heap, (nova_distancia, indice_vizinho))

    return distancias, predecessores

def pegar_vizinhos(ponto):
    vizinhos = []
    indice = buscar_indice(ponto)

    if indice == -1:
        return vizinhos

    for indice_vizinho, trecho in adjacencias[indice]:
        if not trecho.alagado:
            vizinhos.append((pontos[indice_vizinho], trecho.tempo))

    return vizinhos


def calcular_passos(origem, destino):
    indice_origem = buscar_indice(origem)
    indice_destino = buscar_indice(destino)

    if indice_origem == -1 or indice_destino == -1:
        return "NAOEXISTE"

    if indice_origem == indice_destino:
        return "0"

    visitados = [False] * len(pontos)
    fila = [(indice_origem, 0)]

    visitados[indice_origem] = True
    inicio = 0

    while inicio < len(fila):
        atual, passos = fila[inicio]
        inicio += 1

        if atual == indice_destino:
            return str(passos)

        for vizinho, trecho in adjacencias[atual]:

            if trecho.alagado:
                continue

            if not visitados[vizinho]:
                visitados[vizinho] = True
                fila.append((vizinho, passos + 1))

    return "SEMCAMINHO"


def achar_rota(origem, destino):
    indice_destino = buscar_indice(destino)

    if buscar_indice(origem) == -1 or indice_destino == -1:
        return None, None

    distancias, predecessores = dijkstra(origem, indice_destino)

    if distancias[indice_destino] == float("inf"):
        return None, None

    caminho = []
    atual = indice_destino

    # reconstrucao do caminho
    while atual != -1:
        caminho.append(pontos[atual])
        atual = predecessores[atual]

    # inverte o caminho manualmente
    rota = []

    for i in range(len(caminho) - 1, -1, -1):
        rota.append(caminho[i])

    return distancias[indice_destino], rota


def calcular_tempo(origem, destino):
    indice_origem = buscar_indice(origem)
    indice_destino = buscar_indice(destino)

    if indice_origem == -1 or indice_destino == -1:
        return "NAOEXISTE"

    if indice_origem == indice_destino:
        return "0"

    distancias, _ = dijkstra(origem, indice_destino)

    if distancias[indice_destino] == float("inf"):
        return "SEMCAMINHO"

    return str(distancias[indice_destino])

def calcular_rota(origem, destino):
    if buscar_indice(origem) == -1 or buscar_indice(destino) == -1:
        return "NAOEXISTE"
    if origem == destino:
        return "0 " + origem

    tempo, rota = achar_rota(origem, destino)
    if rota == None:
        return "SEMCAMINHO"

    texto = str(tempo)
    for ponto in rota:
        texto = texto + " " + ponto
    return texto

def buscar_ubs_proxima(origem):
    if origem not in pontos:
        return "NAOEXISTE"
        
    if origem in e_ubs:
        return f"{origem} 0"

    if len(e_ubs) == 0:
        return "NENHUMA" 

    distancias, predecessores = dijkstra(origem)

    melhor_ubs = None
    menor_tempo = float("inf")

    for ubs in e_ubs:
        indice = buscar_indice(ubs)
        tempo = distancias[indice]

        if tempo == float("inf"):
            continue

        if tempo < menor_tempo:
            menor_tempo = tempo
            melhor_ubs = ubs

        elif tempo == menor_tempo:
            if ubs < melhor_ubs:
                melhor_ubs = ubs

    if melhor_ubs is None:
        return "NENHUMA"

    return f"{melhor_ubs} {menor_tempo}"


def listar_isolados():
    visitados = [False] * len(pontos)
    fila = []

    # coloca as UBS como ponto de partida
    for ubs in e_ubs:
        indice = buscar_indice(ubs)
        visitados[indice] = True
        fila.append(indice)

    inicio = 0

    # BFS com multiplas origens
    while inicio < len(fila):
        atual = fila[inicio]
        inicio += 1

        for vizinho, trecho in adjacencias[atual]:

            if trecho.alagado:
                continue

            if not visitados[vizinho]:
                visitados[vizinho] = True
                fila.append(vizinho)

    # identifica os pontos isolados
    isolados = []

    for i in range(len(pontos)):
        if not visitados[i]:
            isolados.append(pontos[i])

    # insertion sort
    for i in range(1, len(isolados)):
        chave = isolados[i]
        j = i - 1

        while j >= 0 and isolados[j] > chave:
            isolados[j + 1] = isolados[j]
            j -= 1

        isolados[j + 1] = chave

    print(len(isolados))

    for ponto in isolados:
        print(ponto)


caminho_arquivo = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "carga_01000.txt"
with open(caminho_arquivo, encoding="utf-8") as arquivo:
    linhas = arquivo.readlines()

inicio = time.perf_counter()

# Leitura basica do texto convertendo os comandos
for linha in linhas:
    partes = linha.split()
    if len(partes) == 0 or partes[0][0] == "#":
        continue

    comando = partes[0]

    if comando == "PONTO":
        codigo = partes[1]
        ubs = (len(partes) > 2 and partes[2] == "UBS")
        print(adicionar_ponto(codigo, ubs)) # coloquei o print nas partes que dá pra rodar
    elif comando == "TRECHO":               # pra ja ir conseguindo rodar o codigo
        print(adicionar_trecho(partes[1], partes[2], int(partes[3])))
    elif comando == "ALAGA":
        print(alagar_trecho(partes[1], partes[2]))
    elif comando == "LIBERA":
        print(liberar_trecho(partes[1], partes[2]))
    elif comando == "PASSOS":
        print(calcular_passos(partes[1], partes[2]))
    elif comando == "TEMPO":
        print(calcular_tempo(partes[1], partes[2]))
    elif comando == "ROTA":
        print(calcular_rota(partes[1], partes[2]))
    elif comando == "UBSPROX":
        print(buscar_ubs_proxima(partes[1]))
    elif comando == "ISOLADOS":
        listar_isolados()

fim = time.perf_counter()
tempo_ms = (fim - inicio) * 1000
print(f"TEMPO_MS {tempo_ms:.2f}", file=sys.stderr)
