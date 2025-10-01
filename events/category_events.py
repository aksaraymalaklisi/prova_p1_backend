"""
Eventos de domínio relacionados a Category.

Este módulo define eventos simples (como dataclasses) usados pela entidade
`Category` para registrar mudanças importantes do seu ciclo de vida.

Os eventos têm um `category_id` obrigatório, um `timestamp` UTC (padrão)
e um `payload` opcional que pode conter dados adicionais úteis para
consumidores dos eventos.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional
import datetime

@dataclass
class DomainEvent:
    """
    Base genérica para eventos do domínio relacionados a Category.

    A classe encapsula os campos comuns esperados em quase todos os
    eventos: identificador da categoria e um timestamp UTC timezone-aware
    (padrão) além de um payload opcional com informações extras.
    """

    category_id: str
    # Timestamp UTC timezone-aware (default: momento da criação do objeto)
    timestamp: datetime.datetime = field(
        default_factory=lambda: datetime.datetime.now(datetime.timezone.utc)
    )
    # Payload opcional para transportar dados (por exemplo, snapshot da entidade)
    payload: Optional[Dict[str, Any]] = None

    def __repr__(self) -> str:
        # Representação compacta útil em logs e debugging
        return f"<{self.__class__.__name__} category_id={self.category_id} timestamp={self.timestamp.isoformat()}>"


@dataclass
class CategoryCreated(DomainEvent):
    """
    Evento disparado quando uma Category é criada.

    O `payload` costuma conter um snapshot (dicionário) da entidade criada.
    """

    payload: Optional[Dict[str, Any]] = None

@dataclass
class CategoryUpdated(DomainEvent):
    """
    Evento disparado quando uma Category é atualizada.

    O campo `updated_fields` deve conter um mapa com chaves dos campos
    alterados apontando para um dict {"old": ..., "new": ...}.
    """

    updated_fields: Dict[str, Any] = field(default_factory=dict)

@dataclass
class CategoryActivated(DomainEvent):
    """Evento disparado quando uma Category é ativada."""

@dataclass
class CategoryDeactivated(DomainEvent):
    """Evento disparado quando uma Category é desativada."""

