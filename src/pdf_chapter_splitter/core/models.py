from dataclasses import dataclass, field
from typing import Optional, Dict, Any


@dataclass
class Chapter:
    title: str
    start_page: int
    end_page: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def page_range(self) -> str:
        if self.end_page is None:
            return f"Page {self.start_page}"
        return f"Pages {self.start_page}-{self.end_page}"
    
    def __str__(self) -> str:
        return f"Chapter: {self.title} ({self.page_range})"