import random
from typing import Dict, Any
from datetime import datetime

class MockThermostatAPI:
    """Mock thermostat API for demonstration purposes"""

    def __init__(self):
        self.current_temp = 72
        self.target_temp = 75
        self.system_status = "running"
        self.last_adjusted = None

    def get_status(self) -> Dict[str, Any]:
        """Get current thermostat status"""
        return {
            "current_temperature": self.current_temp,
            "target_temperature": self.target_temp,
            "system_status": self.system_status,
            "last_adjusted": self.last_adjusted,
            "energy_saving_mode": self.target_temp > 76,
            "estimated_monthly_cost": self._calculate_estimated_cost()
        }

    def set_temperature(self, new_temp: int, reason: str = "") -> Dict[str, Any]:
        """Set new target temperature"""
        old_temp = self.target_temp
        self.target_temp = new_temp
        self.last_adjusted = datetime.now().isoformat()

        # Simulate current temp gradually adjusting
        if new_temp > self.current_temp:
            self.current_temp = min(new_temp, self.current_temp + random.randint(1, 3))
        else:
            self.current_temp = max(new_temp, self.current_temp - random.randint(1, 3))

        savings = self._calculate_savings(old_temp, new_temp)

        return {
            "success": True,
            "old_temperature": old_temp,
            "new_temperature": new_temp,
            "current_temperature": self.current_temp,
            "adjusted_at": self.last_adjusted,
            "reason": reason,
            "estimated_monthly_savings": savings,
            "message": f"Temperature adjusted from {old_temp}°F to {new_temp}°F. Estimated monthly savings: ${savings:.2f}"
        }

    def _calculate_estimated_cost(self) -> float:
        """Calculate estimated monthly cost based on target temperature"""
        base_cost = 450  # Base monthly cost at 75°F
        temp_diff = self.target_temp - 75
        cost_per_degree = 25  # $25 per degree difference

        estimated_cost = base_cost - (temp_diff * cost_per_degree)
        return max(200, estimated_cost)  # Minimum $200/month

    def _calculate_savings(self, old_temp: int, new_temp: int) -> float:
        """Calculate monthly savings from temperature change"""
        temp_diff = old_temp - new_temp  # Positive if reducing temperature (cooling costs)
        return max(0, temp_diff * 25)  # $25 savings per degree reduction

    def get_optimization_suggestions(self) -> Dict[str, Any]:
        """Get thermostat optimization suggestions"""
        suggestions = []

        if self.target_temp < 76:
            potential_savings = (76 - self.target_temp) * 25
            suggestions.append({
                "action": f"Increase temperature to 76°F",
                "current": f"{self.target_temp}°F",
                "recommended": "76°F",
                "monthly_savings": potential_savings,
                "reason": "Optimal balance of comfort and energy efficiency"
            })

        if self.target_temp < 78:
            aggressive_savings = (78 - self.target_temp) * 25
            suggestions.append({
                "action": f"Increase temperature to 78°F (aggressive savings)",
                "current": f"{self.target_temp}°F",
                "recommended": "78°F",
                "monthly_savings": aggressive_savings,
                "reason": "Maximum energy savings during peak usage periods"
            })

        return {
            "current_status": self.get_status(),
            "suggestions": suggestions,
            "estimated_annual_impact": sum(s["monthly_savings"] * 12 for s in suggestions[:1])  # Use first suggestion
        }

# Global instance for demo
mock_thermostat = MockThermostatAPI()