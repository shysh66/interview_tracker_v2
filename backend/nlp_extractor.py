import re
from datetime import datetime
from typing import Optional, Dict, Any
from dateutil import parser as date_parser
from models import ActivityType
import os


class ActivityExtractor:
    """Extracts structured information from natural language activity descriptions"""

    # Activity type patterns
    ACTIVITY_PATTERNS = {
        ActivityType.SENT_CV: [
            r"sent\s+(?:my\s+)?cv",
            r"submitted\s+(?:my\s+)?(?:cv|resume|application)",
            r"applied",
        ],
        ActivityType.CV_FORWARDED: [
            r"forwarded\s+(?:my\s+)?cv",
            r"referred\s+(?:me|my\s+cv)",
        ],
        ActivityType.SCREENING_INTERVIEW: [
            r"screening\s+interview",
            r"phone\s+screen",
            r"initial\s+interview",
        ],
        ActivityType.TECHNICAL_INTERVIEW: [
            r"technical\s+interview",
            r"tech\s+interview",
            r"coding\s+interview",
        ],
        ActivityType.DIRECTOR_VP_INTERVIEW: [
            r"director\s+interview",
            r"vp\s+interview",
            r"(?:director|vp)\s+(?:interview|meeting)",
        ],
        ActivityType.HR_INTERVIEW: [
            r"hr\s+interview",
            r"human\s+resources\s+interview",
        ],
        ActivityType.REFERENCES_CHECK: [
            r"references\s+check",
            r"reference\s+check",
        ],
        ActivityType.OFFER: [
            r"received\s+(?:an\s+)?offer",
            r"got\s+(?:an\s+)?offer",
            r"offer\s+received",
        ],
        ActivityType.REJECTION: [
            r"rejected",
            r"rejection",
            r"didn't\s+get\s+the\s+(?:job|position)",
            r"not\s+selected",
        ],
        ActivityType.FOUND_POSITION: [
            r"found\s+(?:a\s+)?position",
            r"discovered\s+(?:a\s+)?(?:job|position)",
        ],
    }

    # Company name patterns (common tech companies, can be extended)
    COMPANY_PATTERN = r"(?:at|with|from|to|@)\s+([A-Z][A-Za-z0-9&\s]+?)(?:\s+(?:for|on|at|as)|$)"

    # Position patterns
    POSITION_PATTERN = r"(?:for|as)\s+([A-Za-z0-9/\s]+?)\s+(?:position|role|at|on)"

    # Date patterns
    DATE_PATTERNS = [
        r"on\s+(?:the\s+)?(\d{1,2}[./]\d{1,2}(?:[./]\d{2,4})?)",
        r"(?:on|at)\s+(\d{1,2}[./]\d{1,2}(?:[./]\d{2,4})?)",
    ]

    # Contact person patterns
    CONTACT_PATTERN = r"(?:with|from)\s+([A-Z][a-z]+(?:,?\s+the\s+[A-Z]+)?)"

    def extract_activity_type(self, text: str) -> ActivityType:
        """Extract activity type from text"""
        text_lower = text.lower()

        for activity_type, patterns in self.ACTIVITY_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    return activity_type

        # Default to OTHER if no match
        return ActivityType.OTHER

    def extract_company(self, text: str) -> Optional[str]:
        """Extract company name from text"""
        match = re.search(self.COMPANY_PATTERN, text, re.IGNORECASE)
        if match:
            company = match.group(1).strip()
            # Clean up common trailing words
            company = re.sub(r"\s+(for|on|at|as)$", "", company, flags=re.IGNORECASE)
            return company.strip()
        return None

    def extract_position(self, text: str) -> Optional[str]:
        """Extract position/role from text"""
        match = re.search(self.POSITION_PATTERN, text, re.IGNORECASE)
        if match:
            position = match.group(1).strip()
            return position
        return None

    def extract_date(self, text: str) -> Optional[datetime]:
        """Extract date from text"""
        for pattern in self.DATE_PATTERNS:
            match = re.search(pattern, text)
            if match:
                date_str = match.group(1)
                try:
                    # Parse the date - handle various formats
                    parsed_date = date_parser.parse(date_str, dayfirst=True)
                    # If only day and month provided, assume current year if date is in the future
                    if parsed_date.year == datetime.now().year and parsed_date > datetime.now():
                        # It might be from previous year
                        parsed_date = parsed_date.replace(year=parsed_date.year - 1)
                    return parsed_date
                except (ValueError, OverflowError):
                    continue
        return None

    def extract_contact_person(self, text: str) -> Optional[str]:
        """Extract contact person name from text"""
        match = re.search(self.CONTACT_PATTERN, text)
        if match:
            return match.group(1).strip()
        return None

    def extract(self, text: str) -> Dict[str, Any]:
        """
        Extract all information from activity text

        Returns:
            Dict with keys: activity_type, company, position, date, contact_person
        """
        result = {
            "activity_type": self.extract_activity_type(text),
            "company": self.extract_company(text),
            "position": self.extract_position(text),
            "date": self.extract_date(text),
            "contact_person": self.extract_contact_person(text),
            "original_text": text,
        }

        # If no date found, use today
        if result["date"] is None:
            result["date"] = datetime.now()

        return result


# Optional: AI-powered extraction using Anthropic Claude API
class AIActivityExtractor:
    """
    Enhanced extractor using Claude API for more accurate extraction
    Falls back to pattern-based extraction if API is not available
    """

    def __init__(self):
        self.pattern_extractor = ActivityExtractor()
        self.api_key = os.getenv("ANTHROPIC_API_KEY")

    async def extract(self, text: str) -> Dict[str, Any]:
        """Extract information using AI or fallback to patterns"""
        if self.api_key:
            try:
                return await self._extract_with_ai(text)
            except Exception as e:
                print(f"AI extraction failed, falling back to patterns: {e}")
                return self.pattern_extractor.extract(text)
        else:
            return self.pattern_extractor.extract(text)

    async def _extract_with_ai(self, text: str) -> Dict[str, Any]:
        """Extract using Claude API"""
        from anthropic import AsyncAnthropic

        client = AsyncAnthropic(api_key=self.api_key)

        prompt = f"""Extract the following information from this job application activity:

Activity: "{text}"

Extract:
1. Activity type (one of: found_position, sent_cv, cv_forwarded, screening_interview, technical_interview, director_vp_interview, hr_interview, references_check, offer, rejection, other)
2. Company name
3. Position/role title
4. Date (format: YYYY-MM-DD, if not specified assume today: {datetime.now().strftime('%Y-%m-%d')})
5. Contact person name (if mentioned)

Respond in this exact JSON format:
{{
    "activity_type": "type_here",
    "company": "company name or null",
    "position": "position title or null",
    "date": "YYYY-MM-DD",
    "contact_person": "person name or null"
}}"""

        response = await client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}]
        )

        import json
        result = json.loads(response.content[0].text)

        # Convert activity_type string to enum
        result["activity_type"] = ActivityType(result["activity_type"])

        # Convert date string to datetime
        if result.get("date"):
            result["date"] = datetime.strptime(result["date"], "%Y-%m-%d")

        result["original_text"] = text
        return result
