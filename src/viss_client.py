# -*- coding: utf-8 -*-
"""
VISS API-klient — wrapprar för Vatteninformationssystem Sverige

VISS API använder en enda bas-URL med ?method=... som query-parameter.
Alla anrop: GET https://viss.lansstyrelsen.se/API?method=...&apikey=...&format=Json

Kräver VISS_API_KEY i .env eller miljövariabel.
"""

import os
import logging
import time
from typing import Any, Dict, List, Optional

import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

VISS_BASE_URL = "https://viss.lansstyrelsen.se/API"
VISS_API_KEY = os.environ.get("VISS_API_KEY", "")

_DEFAULT_TIMEOUT = 30.0
_MAX_RETRIES = 2


class VISSClient:
    """Tunn httpx-klient mot VISS REST API."""

    def __init__(self, api_key: str = None, base_url: str = None):
        self.api_key = api_key or VISS_API_KEY
        self.base_url = base_url or VISS_BASE_URL
        self._client = httpx.Client(timeout=_DEFAULT_TIMEOUT)

    def _get(self, method: str, extra_params: dict = None) -> Any:
        """GET med method som query-parameter, API-nyckel, JSON-format och retry."""
        params = {
            "method": method,
            "apikey": self.api_key,
            "format": "Json",
        }
        if extra_params:
            params.update(extra_params)

        last_error = None
        for attempt in range(_MAX_RETRIES + 1):
            try:
                resp = self._client.get(self.base_url, params=params)
                resp.raise_for_status()
                return resp.json()
            except (httpx.HTTPStatusError, httpx.TransportError) as e:
                last_error = e
                logger.warning(f"VISS API {method} försök {attempt + 1} misslyckades: {e}")
                if attempt < _MAX_RETRIES:
                    time.sleep(1 * (attempt + 1))

        raise last_error

    # ------------------------------------------------------------------
    # Publika metoder
    # ------------------------------------------------------------------

    def search_waters(
        self,
        name: str = None,
        eu_cd: str = None,
        category: str = None,
        municipality_code: str = None,
        county_code: str = None,
    ) -> List[Dict]:
        """Sök vattenförekomster. Returnerar rå-lista från API."""
        params: dict[str, str] = {}
        if name:
            params["freetextsearch"] = name
        if eu_cd:
            params["watereucd"] = eu_cd
        if category:
            params["watercategory"] = category
        if municipality_code:
            params["municipalitycode"] = municipality_code
        if county_code:
            params["countycode"] = county_code

        data = self._get("waters", params)
        return data if isinstance(data, list) else []

    def get_classification(self, eu_cd: str, cycle: int = 3) -> List[Dict]:
        """
        Hämta statusklassning med motiveringar.
        Returnerar lista med vattenförekomster, vardera med 'Motivations'.
        """
        data = self._get("waterclassificationmotivations", {
            "watereucd": eu_cd,
            "managementcycleidentifier": str(cycle),
        })
        return data if isinstance(data, list) else []

    def get_mkn(self, eu_cd: str) -> List[Dict]:
        """Hämta miljökvalitetsnormer."""
        data = self._get("mkn", {"watereucd": eu_cd})
        return data if isinstance(data, list) else []

    def get_measures(self, eu_cd: str) -> List[Dict]:
        """Hämta åtgärder kopplade till vattenförekomst."""
        data = self._get("measures", {"watereucd": eu_cd})
        return data if isinstance(data, list) else []

    def close(self):
        self._client.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
