import re


class FailureAnalyzer:

    def sanitize(self, message):
        message = re.sub(
            r"Bearer\s+[A-Za-z0-9._~-]+",
            "Bearer [REDACTED]",
            str(message),
            flags=re.IGNORECASE
        )

        message = re.sub(
            r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}",
            "[EMAIL REDACTED]",
            message
        )

        return message

    def classify(self, message):
        text = message.lower()

        if any(word in text for word in [
            "timeout", "timed out", "connection refused"
        ]):
            return "ENVIRONMENT_OR_TIMEOUT"

        if any(word in text for word in [
            "locator", "strict mode violation"
        ]):
            return "LOCATOR_FAILURE"

        if any(word in text for word in [
            "sqlite", "integrityerror", "database"
        ]):
            return "DATABASE_FAILURE"

        if any(word in text for word in [
            "401", "403", "unauthorized", "forbidden"
        ]):
            return "AUTHENTICATION_OR_AUTHORIZATION"

        if re.search(
            r"\b(assertionerror|assert|expected)\b",
            text
        ):
            return "ASSERTION_FAILURE"

        return "UNKNOWN_FAILURE"

    def analyze(self, test_name, error):
        sanitized_error = self.sanitize(error)

        return {
            "test_name": test_name,
            "category": self.classify(sanitized_error),
            "error": sanitized_error,
            "requires_review": True
        }

    def generate_prompt(self, analysis):
        return (
            "Act as a senior SDET investigating a test failure.\n"
            "Identify possible root causes and supporting evidence.\n"
            "Distinguish application defects, automation defects "
            "and environment failures.\n"
            "Suggest debugging steps and potential fixes.\n"
            "Do not claim a confirmed root cause without evidence.\n\n"
            f"Test: {analysis['test_name']}\n"
            f"Category: {analysis['category']}\n"
            f"Error: {analysis['error']}"
        )
