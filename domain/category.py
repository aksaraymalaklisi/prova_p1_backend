"""
Domain entity: Category

Este módulo define a entidade de domínio 'Category' sem dependência de
frameworks. A entidade encapsula validações, comportamento e a geração
de eventos de domínio associados ao seu ciclo de vida.

Regras principais:
- `name` é obrigatório, é uma string e tem tamanho máximo definido por
  `MAX_NAME`.
- `description` é opcional (string, default "").
- `is_active` é opcional (boolean, default True).
- `id` é opcional; se não for fornecido, um UUID4 será gerado.
"""

import uuid
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

# Limite máximo de caracteres permitido para o campo `name`.
MAX_NAME = 255


@dataclass
class Category:
    """
    Representa uma categoria do domínio.

    Campos principais:
    - name: identificador legível/obrigatório (string, <= MAX_NAME)
    - description: texto livre (opcional)
    - is_active: flag para ativação (padrão True)
    - id: identificador único (string UUID) — gerado automaticamente se ausente

    A entidade também mantém uma lista `events` (não exposta na repr) onde
    são acumulados eventos de domínio gerados pelas operações da entidade
    (criação, atualização, ativação/desativação).
    """

    name: str
    description: str = ""
    is_active: bool = True
    id: Optional[str] = field(default=None)
    # Eventos de domínio gerados durante o ciclo de vida da entidade
    events: List[Any] = field(default_factory=list, init=False, repr=False)

    # Construtor inteligente / normalizações e validações iniciais
    def __post_init__(self):
        # Gera um UUID4 para `id` caso não tenha sido informado.
        if not self.id:
            self.id = str(uuid.uuid4())

        # Validar e normalizar campos públicos
        self.name = self._validate_name(self.name)
        # Garantir que description seja sempre string ('' quando None/False)
        self.description = self.description or ""
        # Normalizar para booleano garantido
        self.is_active = bool(self.is_active)

        # Registrar evento de criação. Import local evita dependências
        # circulares ao importar o módulo de eventos no nível do pacote.
        try:
            from events.category_events import CategoryCreated

            # Payload pode conter os dados atuais da entidade
            self.events.append(CategoryCreated(category_id=self.id, payload=self.to_dict()))
        except Exception:
            # Durante importações iniciais (por exemplo em testes) o módulo
            # de eventos pode não estar disponível — ignoramos neste caso.
            pass

    @staticmethod
    def _validate_name(name: str) -> str:
        """
        Valida e normaliza o campo `name`.

        Regras:
        - Deve ser do tipo str
        - Não pode ser vazio após strip()
        - Deve ter comprimento <= MAX_NAME

        Retorna o nome já strip() se válido, ou lança ValueError.
        """
        if not isinstance(name, str):
            raise ValueError("name deve ser string")
        n = name.strip()
        if not n:
            raise ValueError("name é obrigatório")
        if len(n) > MAX_NAME:
            raise ValueError(f"name deve ter no máximo {MAX_NAME} caracteres")
        return n

    # -----------------
    # Comportamentos
    # -----------------
    def update(self, *, name: Optional[str] = None, description: Optional[str] = None) -> None:
        """
        Atualiza os atributos mutáveis da entidade.

        Apenas campos efetivamente alterados geram um evento de domínio
        do tipo `CategoryUpdated`, com um mapeamento de campos alterados
        contendo os valores antigos e novos.
        """
        # Capturar estado anterior para compor o payload do evento
        old = {"name": self.name, "description": self.description}
        changed: Dict[str, Any] = {}

        if name is not None:
            new_name = self._validate_name(name)
            if new_name != self.name:
                self.name = new_name
                changed["name"] = {"old": old["name"], "new": self.name}

        if description is not None:
            if description != self.description:
                self.description = description
                changed["description"] = {"old": old["description"], "new": self.description}

        # Registrar evento de atualização apenas se houve alguma modificação
        if changed:
            try:
                from events.category_events import CategoryUpdated

                self.events.append(CategoryUpdated(category_id=self.id, updated_fields=changed))
            except Exception:
                # Ignorar problemas com o módulo de eventos durante fases
                # de inicialização/integração leve (ex.: testes unitários)
                pass

    def activate(self) -> None:
        """Marca a categoria como ativa e emite um evento se houve mudança."""
        if not self.is_active:
            self.is_active = True
            try:
                from events.category_events import CategoryActivated

                self.events.append(CategoryActivated(category_id=self.id))
            except Exception:
                pass

    def deactivate(self) -> None:
        """Marca a categoria como inativa e emite um evento se houve mudança."""
        if self.is_active:
            self.is_active = False
            try:
                from events.category_events import CategoryDeactivated

                self.events.append(CategoryDeactivated(category_id=self.id))
            except Exception:
                pass

    # -----------------
    # Representação
    # -----------------
    def __str__(self) -> str:
        # Representação legível para logs e debug
        return f"{self.name} | {self.description} ({self.is_active})"

    def __repr__(self) -> str:
        # Representação curta com id
        return f"<Category {self.name} ({self.id})>"

    # -----------------
    # Serialização / Desserialização
    # -----------------
    def to_dict(self) -> Dict[str, Any]:
        """
        Retorna um dicionário com os atributos principais da entidade.

        O dicionário é útil para persistência simples ou para incluí-lo nos
        payloads dos eventos de domínio.
        """
        return {
            "class_name": self.__class__.__name__,
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "is_active": bool(self.is_active),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Category":
        """
        Reconstrói uma Category a partir do dicionário produzido por to_dict.

        Observação: ao reconstruir uma entidade a partir de dados persistidos,
        não queremos re-disparar eventos de criação. Por isso a lista `events`
        é limpa após a criação da instância.
        """
        cat = cls(
            name=data.get("name", ""),
            description=data.get("description", ""),
            is_active=data.get("is_active", True),
            id=data.get("id"),
        )
        # Não tratar reconstrução como criação: limpar eventos gerados pelo __post_init__
        cat.events.clear()
        return cat