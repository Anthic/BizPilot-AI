from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List


@dataclass
class NormalizedRecord :
    """
    Every connector outputs this shape.
    Agents ONLY ever see NormalizedRecords — never raw API responses.
    """    
    table : str
    business_id : str
    data : dict

class BaseConnector(ABC): 
    """
    Contract that ALL connectors must implement.
    Adding a new connector (Facebook, bKash, POS) = subclass this + implement 3 methods.
    Agent code NEVER changes when a new connector is added.
    """
    def __init__(self, business_id : str) :
        self.business_id = business_id
    @abstractmethod
    def pull_data(self) -> List[NormalizedRecord]: 
        """Fetch raw data from external source and normalize it."""
        pass
    @abstractmethod
    def  get_status (self) -> dict : 
        """Return connector health: last_sync, record_count, errors."""
        pass
    @abstractmethod
    def validate_config(self) -> bool :
        """Check that required credentials/config exist for this connector."""
        pass
