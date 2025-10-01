# Resumo

## @staticmethod

- Um decorador que transforma um método em uma função estática ligada à classe.
- Não recebe implicitamente `self` nem `cls`.
- Útil para utilitários relacionados à classe que não precisam acessar estado da instância ou da classe (por exemplo, validações puras).
- É útil quando:
  - A função tem relação conceitual com a classe, mas não precisa de estado.
  - A função precisar acessar estado da classe, prefira `@classmethod`.
- Exemplo:
  
```python
class Category:
    @staticmethod
    def _validate_name(name: str) -> bool:
        # valida sem acessar self ou cls
        return isinstance(name, str) and 1 <= len(name.strip()) <= 255
```

## Dataclasses

- Introduzidas em Python 3.7 via o decorator `@dataclass`.
- Geram automaticamente métodos como `__init__`, `__repr__` e `__eq__` com base em campos declarados.
- Suportam `field()` para controlar `default`, `default_factory`, `init`, `repr`, entre outros.
- Eles possuem algumas vantagens:
  - Redução de boilerplate.
  - Facilita comparação e serialização de objetos simples.
- Atenção:
  - Para entidades de domínio com lógica complexa, ainda é comum definir métodos adicionais manualmente.
  - Campos mutáveis devem usar `default_factory` para evitar valores compartilhados entre instâncias.
- Exemplo:
  
```python
from dataclasses import dataclass, field
from typing import List

@dataclass
class Category:
    id: str
    name: str
    items: List[str] = field(default_factory=list)
```

## Eventos de Domínio

- Padrão comum em DDD para representar que algo importante aconteceu no domínio.
- Eventos são objetos imutáveis (tipicamente) que descrevem a ocorrência: quem, quando e quais dados.
- Permitem desacoplar efeitos colaterais (ex.: envio de notificações, atualização de projeções, persistência em log) da lógica principal da entidade.
- Como usar:
  - Entidade cria e publica um evento quando uma ação que altera o estado importante acontece.
  - Um mecanismo (dispatcher) registra os handlers interessados e executa assincronamente/serialmente as consequências.
- Exemplo simples de evento:
  
```python
from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class CategoryCreatedEvent:
    category_id: str
    name: str
    occurred_at: datetime
```

- Exemplo de uso na entidade:
  
```python
class Category:
    def __init__(self, id: str, name: str):
        self.id = id
        self.name = name
        self.events = []
        self.events.append(CategoryCreatedEvent(id, name, datetime.utcnow()))
```

## Decoradores

- Funções que recebem outra função e retornam uma função (ou objeto chamável).
- Usados para adicionar comportamento (memoização, checagem de permissões, logging) sem mudar o corpo original.
- Exemplos embutidos: `@staticmethod`, `@classmethod`, `@property`.
- Exemplo de decorador simples:

```python
import functools
def log_call(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Chamando {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

class Service:
    @log_call
    def process(self):
        pass
```

## DDD (Domain-Driven Design)

- Abordagem para modelar software com foco no domínio e suas regras.
- Conceitos principais:
  - Entidades: possuem identidade (ex.: Category) e invariantes que devem ser preservados.
  - Value Objects: iguais por valor, imutáveis (ex.: Money, Email).
  - Agregados: grupo de objetos com uma raiz (Aggregate Root) que garante consistência.
  - Repositórios: abstraem persistência para recuperar e salvar agregados.
  - Serviços de Domínio: operações que não pertencem naturalmente a uma entidade específica.
  - Eventos de Domínio: descrevem ocorrências significativas no domínio.
- Exemplos de padrões no projeto:
  - A classe `Category` como entidade que garante validações no seu construtor/métodos.
  - Repositórios para persistência e abstração de infraestrutura.
  - Eventos em `events/category_events.py` para sinalizar mudanças importantes.
- É útil quando for:
  - Modelar usando linguagem ubíqua (ubiquitous language) para manter alinhamento com especialistas do domínio.
  - Manter regras de negócio dentro das entidades/agregados; infraestrutura em camadas separadas.
  - Fazer pequenas iterações de modelagem com feedback do domínio.

## Como estes conceitos aparecem no código entregue

- A classe `Category` é uma entidade (usa `@dataclass` para reduzir boilerplate).
- `@staticmethod` aparece na validação de nome (`_validate_name`) que não precisa de `self`.
- Eventos de domínio foram modelados em `events/category_events.py` e são registrados em `Category.events`.
- Além disso, implicado pelas menções anteriores, o código utiliza extensivamente decorators e dataclasses.
