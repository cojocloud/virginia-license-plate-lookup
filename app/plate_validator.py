"""
Virginia License Plate Validator
Supports historical and modern plate patterns.
"""
import random
import re


class VirginiaPlateValidator:
    def __init__(self):
        # Comprehensive regex patterns keyed by human-readable format labels.
        # Order matters: specific modern patterns are checked before the Personalized catch-all,
        # and numeric-only historical patterns are checked before alphanumeric ones.
        self.patterns = {
            # Modern Formats (1993-Present) — specific patterns first
            "Standard: 3 letters + dash + 4 digits (ABC-1234)": r"^[A-Z]{3}\d{4}$",
            "Dealer: DA + 5 digits (DA12345)": r"^DA\d{5}$",
            "Government/Exempt: EX + 5 digits (EX12345)": r"^EX\d{5}$",
            "Commercial: 5 digits + letter (12345A)": r"^\d{5}[A-Z]$",
            "Motorcycle: 2 letters + 4 digits (AB1234)": r"^[A-Z]{2}\d{4}$",
            # Historical Formats — numeric-only, won't collide with Personalized
            "1906-1915: Simple numeric (1-4 digits)": r"^\d{1,4}$",
            "1916-1932: Numeric (5-6 digits)": r"^\d{5,6}$",
            "1933-1945: 2 letters + 3 digits (AB123)": r"^[A-Z]{2}\d{3}$",
            "1960-1992: 3 letters + 3 digits (ABC123)": r"^[A-Z]{3}\d{3}$",
            # Personalized catch-all (last)
            "Personalized: 2-7 alphanumeric characters": r"^[A-Z0-9]{2,7}$",
        }

        self.format_groups = {
            "historical_formats_pre_1993": [
                "1906-1915: Simple numeric (1-4 digits)",
                "1916-1932: Numeric (5-6 digits)",
                "1933-1945: 2 letters + 3 digits (AB123)",
                "1946-1959: 2 letters + 4 digits (AB1234)",
                "1960-1992: 3 letters + 3 digits (ABC123)",
            ],
            "modern_formats_1993_present": [
                "Standard: 3 letters + dash + 4 digits (ABC-1234)",
                "Personalized: 2-7 alphanumeric characters",
                "Motorcycle: 2 letters + 4 digits (AB1234)",
                "Commercial: 5 digits + letter (12345A)",
                "Dealer: DA + 5 digits (DA12345)",
                "Government/Exempt: EX + 5 digits (EX12345)",
            ],
        }

        self._letters = (
            "ABCDEFGHJKLMNPRSTUVWXYZ"  # no I, O, Q (commonly excluded on VA plates)
        )

    def sanitize_plate(self, plate_number):
        """Normalize user input before validation."""
        if plate_number is None:
            return ""
        return str(plate_number).upper().strip()

    def suggest_corrections(self, plate):
        """Suggest likely corrections for common OCR/typing mistakes."""
        suggestions = []
        replacement_candidates = [
            plate.replace("O", "0"),
            plate.replace("0", "O"),
            plate.replace("I", "1"),
            plate.replace("1", "I"),
            plate.replace("-", ""),
            plate.replace(" ", ""),
        ]

        seen = set()
        for candidate in replacement_candidates:
            if candidate in seen:
                continue
            seen.add(candidate)
            if candidate != plate and self.validate_plate(candidate)[0]:
                suggestions.append(candidate)

        return suggestions[:3]

    def validate_plate(self, plate_number):
        """
        Validate a Virginia license plate.
        Returns: (is_valid, format_type, message)
        """
        plate = self.sanitize_plate(plate_number)
        if not plate:
            return False, "Invalid", "Plate number cannot be empty"

        plate_compact = plate.replace(" ", "").replace("-", "")

        if len(plate_compact) < 1 or len(plate_compact) > 7:
            return (
                False,
                "Invalid",
                "Plate must be 1-7 characters (excluding spaces/hyphens)",
            )

        # Virginia hyphens and spaces are purely visual separators — always validate compact form.
        for label, pattern in self.patterns.items():
            if re.match(pattern, plate_compact):
                return True, label, f"Valid format: {label}"

        return False, "Invalid", "Does not match known Virginia plate patterns"

    def generate_random_plate(self):
        letters = "".join(random.choices(self._letters, k=3))
        digits = "".join(random.choices("0123456789", k=4))
        return f"{letters}-{digits}"

    def get_format_catalog(self):
        """Return browser-ready format catalog."""
        return {
            "historical_formats_pre_1993": self.format_groups[
                "historical_formats_pre_1993"
            ],
            "modern_formats_1993_present": self.format_groups[
                "modern_formats_1993_present"
            ],
            "patterns": self.patterns,
        }

    def get_plate_info(self, plate_number):
        display_plate = str(plate_number).upper().strip() if plate_number else ""
        plate = self.sanitize_plate(plate_number)
        is_valid, format_type, message = self.validate_plate(plate)
        suggestions = self.suggest_corrections(plate) if not is_valid else []

        return {
            "plate": display_plate,
            "is_valid": is_valid,
            "format_type": format_type,
            "message": message,
            "character_count": len(plate.replace(" ", "").replace("-", "")),
            "has_special_chars": any(c in plate for c in " -"),
            "suggested_correction": suggestions[0] if suggestions else None,
            "suggestions": suggestions,
        }


validator = VirginiaPlateValidator()
