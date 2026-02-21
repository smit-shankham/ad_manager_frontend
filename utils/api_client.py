"""API client for backend communication"""

import requests
import streamlit as st
from utils.config import BACKEND_URL, API_VERSION, USER_API_VERSION
from typing import Optional, Dict, Any


class UserAPIClient:
    """API client for user-side endpoints (/ads/v1/...)"""

    @staticmethod
    def get_headers() -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if st.session_state.get("access_token"):
            headers["Authorization"] = f"Bearer {st.session_state['access_token']}"
        return headers

    @staticmethod
    def post(endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        url = f"{BACKEND_URL}{USER_API_VERSION}{endpoint}"
        try:
            response = requests.post(url, json=data, headers=UserAPIClient.get_headers())
            return UserAPIClient._handle_response(response)
        except Exception as e:
            return {"success": False, "error": str(e)}

    @staticmethod
    def get(endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        url = f"{BACKEND_URL}{USER_API_VERSION}{endpoint}"
        try:
            response = requests.get(url, params=params, headers=UserAPIClient.get_headers())
            return UserAPIClient._handle_response(response)
        except Exception as e:
            return {"success": False, "error": str(e)}

    @staticmethod
    def _handle_response(response: requests.Response) -> Dict[str, Any]:
        try:
            data = response.json()
            if 200 <= response.status_code < 300:
                return {"success": True, "data": data}
            else:
                error_msg = data.get("detail", "Unknown error")
                if isinstance(error_msg, list) and len(error_msg) > 0:
                    error_msg = error_msg[0].get("msg", "Unknown error")
                return {"success": False, "error": error_msg}
        except Exception:
            return {"success": False, "error": f"HTTP {response.status_code}"}


class APIClient:
    """Client for making API requests to the backend"""
    
    @staticmethod
    def get_headers() -> Dict[str, str]:
        """Get headers with authentication token"""
        headers = {"Content-Type": "application/json"}
        if st.session_state.get("access_token"):
            headers["Authorization"] = f"Bearer {st.session_state['access_token']}"
        return headers
    
    @staticmethod
    def post(endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """Make POST request"""
        url = f"{BACKEND_URL}{API_VERSION}{endpoint}"
        try:
            response = requests.post(
                url,
                json=data,
                headers=APIClient.get_headers()
            )
            return APIClient._handle_response(response)
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def get(endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Make GET request"""
        url = f"{BACKEND_URL}{API_VERSION}{endpoint}"
        try:
            response = requests.get(
                url,
                params=params,
                headers=APIClient.get_headers()
            )
            return APIClient._handle_response(response)
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def put(endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """Make PUT request"""
        url = f"{BACKEND_URL}{API_VERSION}{endpoint}"
        try:
            response = requests.put(
                url,
                json=data,
                headers=APIClient.get_headers()
            )
            return APIClient._handle_response(response)
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def delete(endpoint: str) -> Dict[str, Any]:
        """Make DELETE request"""
        url = f"{BACKEND_URL}{API_VERSION}{endpoint}"
        try:
            response = requests.delete(
                url,
                headers=APIClient.get_headers()
            )
            return APIClient._handle_response(response)
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def health_check() -> Dict[str, Any]:
        """Check backend health (without API version prefix)"""
        url = f"{BACKEND_URL}/health"
        try:
            response = requests.get(url, timeout=2)
            return APIClient._handle_response(response)
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def _handle_response(response: requests.Response) -> Dict[str, Any]:
        """Handle API response"""
        try:
            data = response.json()
            if response.status_code >= 200 and response.status_code < 300:
                return {"success": True, "data": data}
            else:
                error_msg = data.get("detail", "Unknown error")
                if isinstance(error_msg, list) and len(error_msg) > 0:
                    error_msg = error_msg[0].get("msg", "Unknown error")
                return {"success": False, "error": error_msg}
        except:
            return {"success": False, "error": f"HTTP {response.status_code}"}
