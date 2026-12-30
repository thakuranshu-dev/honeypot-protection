import re
from typing import List, Dict
from config.settings import (
    BANK_ACCOUNT_PATTERN,
    UPI_PATTERN,
    PHISHING_URL_PATTERN
)

class IntelligenceExtractor:
    """Extract actionable intelligence from scam conversations."""
    
    @staticmethod
    def extract_bank_accounts(text: str) -> List[str]:
        """Extract potential bank account numbers."""
        # Look for sequences of 9-18 digits
        accounts = re.findall(r'\b\d{9,18}\b', text)
        
        # Filter out common false positives (phone numbers, dates, etc.)
        filtered = []
        for account in accounts:
            if len(account) >= 9 and len(account) <= 18:
                filtered.append(account)
        
        return list(set(filtered))
    
    @staticmethod
    def extract_upi_ids(text: str) -> List[str]:
        """Extract UPI IDs (e.g., user@bank)."""
        # UPI pattern: username@bankname
        upi_pattern = r'\b[\w.-]+@[\w.-]+\b'
        upis = re.findall(upi_pattern, text)
        
        # Filter valid UPI patterns
        valid_upis = []
        for upi in upis:
            # Check if it looks like a valid UPI
            if '@' in upi and len(upi) > 5:
                valid_upis.append(upi.lower())
        
        return list(set(valid_upis))
    
    @staticmethod
    def extract_phishing_urls(text: str) -> List[str]:
        """Extract phishing URLs and suspicious links."""
        # Match URLs
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, text)
        
        # Also match shortened URLs and bit.ly style
        shortened_pattern = r'(?:bit\.ly|short\.url|tinyurl|goo\.gl)/[\w]+'
        shortened = re.findall(shortened_pattern, text, re.IGNORECASE)
        
        return list(set(urls + shortened))
    
    @staticmethod
    def extract_email_addresses(text: str) -> List[str]:
        """Extract email addresses."""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        return list(set(emails))
    
    @staticmethod
    def extract_phone_numbers(text: str) -> List[str]:
        """Extract phone numbers."""
        # Match various phone number formats
        phone_patterns = [
            r'\+\d{1,3}[-.\s]?\d{1,14}',  # International format
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # US format
            r'\b\d{10}\b',  # 10 digit number
        ]
        
        phones = []
        for pattern in phone_patterns:
            phones.extend(re.findall(pattern, text))
        
        return list(set(phones))
    
    @staticmethod
    def extract_account_details(text: str) -> Dict[str, List[str]]:
        """Extract credit card numbers, CVV, etc."""
        intelligence = {
            'credit_cards': [],
            'cvv': [],
            'dates': []
        }
        
        # Credit card pattern (16 digits, spaces or dashes optional)
        cc_pattern = r'\b(?:\d{4}[-\s]?){3}\d{4}\b'
        intelligence['credit_cards'] = list(set(re.findall(cc_pattern, text)))
        
        # CVV pattern (3-4 digits after "cvv")
        cvv_pattern = r'(?:cvv|cvc)[\s:]*(\d{3,4})'
        intelligence['cvv'] = list(set(re.findall(cvv_pattern, text, re.IGNORECASE)))
        
        # Date patterns (MM/YY, MM/YYYY)
        date_pattern = r'\b(?:0[1-9]|1[0-2])/(?:\d{2}|\d{4})\b'
        intelligence['dates'] = list(set(re.findall(date_pattern, text)))
        
        return intelligence
    
    @staticmethod
    def extract_all_intelligence(text: str) -> Dict:
        """Extract all types of intelligence from text."""
        extractor = IntelligenceExtractor()
        
        return {
            'bank_accounts': extractor.extract_bank_accounts(text),
            'upi_ids': extractor.extract_upi_ids(text),
            'phishing_urls': extractor.extract_phishing_urls(text),
            'email_addresses': extractor.extract_email_addresses(text),
            'phone_numbers': extractor.extract_phone_numbers(text),
            'account_details': extractor.extract_account_details(text),
            'raw_text': text
        }
