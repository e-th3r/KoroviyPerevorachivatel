
"""
Comprehensive Decision Tree for Fatty Acid Recommendations in Dairy Cattle Nutrition

This module provides sophisticated decision-making logic for fatty acid recommendations
based on scientific nutritional guidelines for lactating dairy cows.
"""

from typing import Dict, List, Tuple, Optional
import math


class AcidDecisionTree:
    """
    Comprehensive decision tree for fatty acid recommendations in dairy cattle nutrition.
    Provides context-aware, scientifically sound recommendations for each fatty acid.
    """
    
    # Optimal ranges for fatty acids in milk fat (% of total fatty acids)
    # Based on scientific literature for lactating dairy cows
    ACID_OPTIMAL_RANGES = {
        "Масляная": {"optimal_low": 2.4, "optimal_high": 4.2, "critical_low": 1.5, "critical_high": 5.0},
        "Капроновая": {"optimal_low": 1.5, "optimal_high": 3.0, "critical_low": 1.0, "critical_high": 4.0},
        "Каприловая": {"optimal_low": 1.0, "optimal_high": 2.0, "critical_low": 0.5, "critical_high": 3.0},
        "Каприновая": {"optimal_low": 2.0, "optimal_high": 3.8, "critical_low": 1.2, "critical_high": 5.0},
        "Деценовая": {"optimal_low": 0.2, "optimal_high": 0.4, "critical_low": 0.1, "critical_high": 0.8},
        "Лауриновая": {"optimal_low": 2.0, "optimal_high": 4.4, "critical_low": 1.2, "critical_high": 6.0},
        "Миристиновая": {"optimal_low": 8.0, "optimal_high": 13.0, "critical_low": 6.0, "critical_high": 16.0},
        "Миристолеиновая": {"optimal_low": 0.6, "optimal_high": 1.5, "critical_low": 0.3, "critical_high": 2.5},
        "Пальмитиновая": {"optimal_low": 21.0, "optimal_high": 32.0, "critical_low": 18.0, "critical_high": 38.0},
        "Пальмитолеиновая": {"optimal_low": 1.3, "optimal_high": 2.4, "critical_low": 0.8, "critical_high": 3.5},
        "Стеариновая": {"optimal_low": 8.0, "optimal_high": 13.5, "critical_low": 5.0, "critical_high": 18.0},
        "Олеиновая": {"optimal_low": 20.0, "optimal_high": 28.0, "critical_low": 15.0, "critical_high": 35.0},
        "Линолевая": {"optimal_low": 2.2, "optimal_high": 5.0, "critical_low": 1.5, "critical_high": 7.0},
        "Линоленовая": {"optimal_low": 0.0, "optimal_high": 1.5, "critical_low": 0.0, "critical_high": 2.5},
        "Арахиновая": {"optimal_low": 0.0, "optimal_high": 1.3, "critical_low": 0.0, "critical_high": 2.0}
    }
    
    # Feed recommendations by acid type
    FEED_RECOMMENDATIONS = {
        "increase_short_chain": [
            "Увеличить долю легкоферментируемых углеводов (крахмал)",
            "Добавить патоку или сахар в пределах 3-5% рациона",
            "Оптимизировать соотношение НДК:крахмал (40:60)",
            "Использовать живые дрожжи для стабилизации брожения"
        ],
        "decrease_short_chain": [
            "Снизить долю легкоферментируемых углеводов",
            "Увеличить эффективную клетчатку (НДК)",
            "Добавить буферные добавки (сода, оксид магния)",
            "Сбалансировать соотношение фураж:концентрат"
        ],
        "increase_medium_chain": [
            "Добавить кокосовый жмых или пальмоядровый жмых",
            "Использовать защищенные жиры с МСТ",
            "Оптимизировать общий уровень жира в рационе (5-6%)",
            "Сбалансировать соотношение ненасыщенных:насыщенных жиров"
        ],
        "decrease_medium_chain": [
            "Снизить долю кокосового и пальмоядрового жмыхов",
            "Заменить часть жиров на источники длинноцепочечных жирных кислот",
            "Оптимизировать общий уровень жира в рационе",
            "Использовать инертные формы жиров"
        ],
        "increase_long_chain_saturated": [
            "Добавить пальмовый жир или пальмовый жмых",
            "Использовать животные жиры в защищенной форме",
            "Оптимизировать уровень крахмала для биогидрогенизации",
            "Сбалансировать соотношение углеводов в рубце"
        ],
        "decrease_long_chain_saturated": [
            "Снизить долю пальмового жира и животных жиров",
            "Увеличить долю ненасыщенных жиров (рапсовый, соевый жмых)",
            "Использовать защищенные формы ненасыщенных жиров",
            "Оптимизировать микробный синтез в рубце"
        ],
        "increase_unsaturated": [
            "Добавить рапсовый жмых или соевый шрот",
            "Использовать льняное семя или льняной жмых",
            "Применять защищенные формы ненасыщенных жиров",
            "Сбалансировать соотношение омега-6:омега-3 (4:1-5:1)"
        ],
        "decrease_unsaturated": [
            "Снизить долю масличных культур и жмыхов",
            "Использовать инертные или защищенные формы жиров",
            "Оптимизировать уровень антиоксидантов в рационе",
            "Сбалансировать соотношение насыщенных:ненасыщенных жиров"
        ],
        "increase_omega3": [
            "Добавить льняное семя или льняной жмых",
            "Использовать рыбную муку или морские водоросли",
            "Включить в рацион свежую траву или люцерну",
            "Применять защищенные формы омега-3 жирных кислот"
        ],
        "decrease_omega3": [
            "Снизить долю льняного семени и рыбной муки",
            "Увеличить долю источников омега-6 жирных кислот",
            "Сбалансировать соотношение омега-6:омега-3",
            "Оптимизировать общий уровень полиненасыщенных жиров"
        ]
    }
    
    # Acid classification by chain length and saturation
    ACID_CLASSIFICATION = {
        "short_chain": ["Масляная", "Капроновая", "Каприловая", "Каприновая"],
        "medium_chain": ["Лауриновая", "Миристиновая", "Миристолеиновая"],
        "long_chain_saturated": ["Пальмитиновая", "Стеариновая", "Арахиновая"],
        "monounsaturated": ["Деценовая", "Пальмитолеиновая", "Олеиновая"],
        "polyunsaturated": ["Линолевая", "Линоленовая"]
    }
    
    def __init__(self):
        """Initialize the decision tree with nutritional guidelines."""
        self.severity_thresholds = {
            "mild": 0.15,    # 15% deviation from optimal
            "moderate": 0.30, # 30% deviation from optimal  
            "severe": 0.50    # 50% deviation from optimal
        }
    
    def get_comprehensive_recommendations(self, acid_name: str, current_value: float, 
                                        target_low: float, target_high: float) -> Dict:
        """
        Generate comprehensive recommendations for a fatty acid.
        
        Args:
            acid_name: Name of the fatty acid in Russian
            current_value: Current predicted value
            target_low: Lower bound of target range
            target_high: Upper bound of target range
            
        Returns:
            Dictionary with status, severity, and detailed recommendations
        """
        # Get optimal ranges
        optimal_ranges = self.ACID_OPTIMAL_RANGES.get(acid_name, {})
        optimal_low = optimal_ranges.get("optimal_low", target_low)
        optimal_high = optimal_ranges.get("optimal_high", target_high)
        
        # Calculate deviation and severity
        deviation, severity = self._calculate_deviation_severity(current_value, optimal_low, optimal_high)
        status = self._determine_status(current_value, optimal_low, optimal_high)
        
        # Generate recommendations based on acid type and deviation
        recommendations = self._generate_acid_specific_recommendations(
            acid_name, current_value, optimal_low, optimal_high, deviation, severity
        )
        
        # Add general nutritional advice
        general_advice = self._get_general_nutritional_advice(acid_name, status, severity)
        
        return {
            "status": status,
            "severity": severity,
            "deviation_percent": deviation,
            "current_value": current_value,
            "optimal_range": (optimal_low, optimal_high),
            "acid_classification": self._get_acid_classification(acid_name),
            "specific_recommendations": recommendations,
            "general_advice": general_advice,
            "feed_suggestions": self._get_feed_suggestions(acid_name, status, severity),
            "monitoring_parameters": self._get_monitoring_parameters(acid_name, status)
        }
    
    def _calculate_deviation_severity(self, value: float, low: float, high: float) -> Tuple[float, str]:
        """Calculate deviation percentage and severity level."""
        if low <= value <= high:
            return 0.0, "optimal"
        
        optimal_mid = (low + high) / 2
        if value < low:
            deviation = (low - value) / optimal_mid
        else:
            deviation = (value - high) / optimal_mid
        
        if deviation <= self.severity_thresholds["mild"]:
            severity = "mild"
        elif deviation <= self.severity_thresholds["moderate"]:
            severity = "moderate"
        else:
            severity = "severe"
            
        return deviation, severity
    
    def _determine_status(self, value: float, low: float, high: float) -> str:
        """Determine the status of the acid value."""
        if value < low:
            return "deficient"
        elif value > high:
            return "excessive"
        else:
            return "optimal"
    
    def _get_acid_classification(self, acid_name: str) -> List[str]:
        """Get classification of the acid by chain length and saturation."""
        classifications = []
        for category, acids in self.ACID_CLASSIFICATION.items():
            if acid_name in acids:
                classifications.append(category)
        return classifications
    
    def _generate_acid_specific_recommendations(self, acid_name: str, value: float, 
                                              low: float, high: float, 
                                              deviation: float, severity: str) -> List[str]:
        """Generate acid-specific recommendations based on scientific guidelines."""
        recommendations = []
        status = self._determine_status(value, low, high)
        
        # Acid-specific logic based on nutritional science
        if acid_name == "Пальмитиновая":
            recommendations.extend(self._get_palmitic_recommendations(value, status, severity))
        elif acid_name == "Олеиновая":
            recommendations.extend(self._get_oleic_recommendations(value, status, severity))
        elif acid_name == "Стеариновая":
            recommendations.extend(self._get_stearic_recommendations(value, status, severity))
        elif acid_name == "Линолевая":
            recommendations.extend(self._get_linoleic_recommendations(value, status, severity))
        elif acid_name == "Линоленовая":
            recommendations.extend(self._get_linolenic_recommendations(value, status, severity))
        elif acid_name in ["Масляная", "Капроновая", "Каприловая", "Каприновая"]:
            recommendations.extend(self._get_short_chain_recommendations(acid_name, value, status, severity))
        elif acid_name in ["Лауриновая", "Миристиновая"]:
            recommendations.extend(self._get_medium_chain_recommendations(acid_name, value, status, severity))
        
        return recommendations
    
    def _get_palmitic_recommendations(self, value: float, status: str, severity: str) -> List[str]:
        """Recommendations for palmitic acid (C16:0)."""
        recs = []
        if status == "deficient":
            recs.extend([
                "Увеличить долю пальмового жира в рационе (до 2-3% СВ)",
                "Добавить защищенные формы пальмитиновой кислоты",
                "Оптимизировать синтез de novo через повышение крахмала",
                "Сбалансировать соотношение ацетат:пропионат в рубце"
            ])
        elif status == "excessive":
            recs.extend([
                "Снизить долю пальмового жира и животных жиров",
                "Заменить часть насыщенных жиров на ненасыщенные",
                "Увеличить долю легкоферментируемых углеводов",
                "Использовать инертные формы жиров"
            ])
        return recs
    
    def _get_oleic_recommendations(self, value: float, status: str, severity: str) -> List[str]:
        """Recommendations for oleic acid (C18:1)."""
        recs = []
        if status == "deficient":
            recs.extend([
                "Добавить рапсовый жмых или рапсовое масло",
                "Использовать защищенные формы олеиновой кислоты",
                "Увеличить долю масличных культур в рационе",
                "Оптимизировать липолиз через баланс энергии"
            ])
        elif status == "excessive":
            recs.extend([
                "Снизить долю рапсового жмыха и масличных культур",
                "Увеличить долю насыщенных жиров",
                "Сбалансировать соотношение ненасыщенных:насыщенных жиров",
                "Использовать инертные формы жиров"
            ])
        return recs
    
    def _get_stearic_recommendations(self, value: float, status: str, severity: str) -> List[str]:
        """Recommendations for stearic acid (C18:0)."""
        recs = []
        if status == "deficient":
            recs.extend([
                "Увеличить уровень биогидрогенизации через оптимизацию pH рубца",
                "Добавить источники линолевой и линоленовой кислот",
                "Оптимизировать микробный синтез в рубце",
                "Сбалансировать соотношение углеводов"
            ])
        elif status == "excessive":
            recs.extend([
                "Снизить уровень биогидрогенизации через изменение состава рациона",
                "Увеличить долю защищенных ненасыщенных жиров",
                "Оптимизировать pH рубца для снижения гидрогенизации",
                "Сбалансировать соотношение фураж:концентрат"
            ])
        return recs
    
    def _get_linoleic_recommendations(self, value: float, status: str, severity: str) -> List[str]:
        """Recommendations for linoleic acid (C18:2)."""
        recs = []
        if status == "deficient":
            recs.extend([
                "Добавить соевый шрот или подсолнечный жмых",
                "Использовать защищенные формы линолевой кислоты",
                "Увеличить долю масличных культур в рационе",
                "Сбалансировать соотношение омега-6:омега-3"
            ])
        elif status == "excessive":
            recs.extend([
                "Снизить долю соевого шрота и подсолнечного жмыха",
                "Увеличить долю источников омега-3 жирных кислот",
                "Использовать инертные формы жиров",
                "Оптимизировать общий уровень полиненасыщенных жиров"
            ])
        return recs
    
    def _get_linolenic_recommendations(self, value: float, status: str, severity: str) -> List[str]:
        """Recommendations for linolenic acid (C18:3)."""
        recs = []
        if status == "deficient":
            recs.extend([
                "Добавить льняное семя или льняной жмых",
                "Использовать защищенные формы линоленовой кислоты",
                "Увеличить долю свежей травы или люцерны в рационе",
                "Сбалансировать соотношение омега-6:омега-3 (4:1-5:1)"
            ])
        elif status == "excessive":
            recs.extend([
                "Снизить долю льняного семени и льняного жмыха",
                "Увеличить долю источников омега-6 жирных кислот",
                "Использовать инертные формы жиров",
                "Оптимизировать общий уровень полиненасыщенных жиров"
            ])
        return recs
    
    def _get_short_chain_recommendations(self, acid_name: str, value: float, status: str, severity: str) -> List[str]:
        """Recommendations for short-chain fatty acids."""
        recs = []
        if status == "deficient":
            recs.extend(self.FEED_RECOMMENDATIONS["increase_short_chain"])
            recs.append("Оптимизировать синтез летучих жирных кислот в рубце")
        elif status == "excessive":
            recs.extend(self.FEED_RECOMMENDATIONS["decrease_short_chain"])
            recs.append("Снизить риск ацидоза через баланс углеводов")
        return recs
    
    def _get_medium_chain_recommendations(self, acid_name: str, value: float, status: str, severity: str) -> List[str]:
        """Recommendations for medium-chain fatty acids."""
        recs = []
        if status == "deficient":
            recs.extend(self.FEED_RECOMMENDATIONS["increase_medium_chain"])
        elif status == "excessive":
            recs.extend(self.FEED_RECOMMENDATIONS["decrease_medium_chain"])
        return recs
    
    def _get_general_nutritional_advice(self, acid_name: str, status: str, severity: str) -> List[str]:
        """Get general nutritional advice based on acid status."""
        advice = []
        
        if status == "optimal":
            advice.extend([
                "Поддерживайте текущий сбалансированный рацион",
                "Продолжайте мониторинг жирнокислотного профиля",
                "Обеспечьте стабильное поступление питательных веществ"
            ])
        elif status in ["deficient", "excessive"]:
            advice.extend([
                "Проведите анализ полного рациона кормления",
                "Оцените фактическое потребление сухого вещества",
                "Проверьте качество и состав кормов",
                "Убедитесь в правильности смешивания рациона"
            ])
            
            if severity == "severe":
                advice.extend([
                    "Рекомендуется консультация с нутрициологом",
                    "Рассмотрите возможность постепенного изменения рациона",
                    "Увеличьте частоту мониторинга показателей"
                ])
        
        return advice
    
    def _get_feed_suggestions(self, acid_name: str, status: str, severity: str) -> List[str]:
        """Get specific feed suggestions based on acid type and status."""
        suggestions = []
        acid_class = self._get_acid_classification(acid_name)
        
        if status == "deficient":
            if "short_chain" in acid_class:
                suggestions.extend([
                    "Кукурузный силос с оптимальной зрелостью",
                    "Ячмень или пшеница с высокой ферментируемостью",
                    "Патока свекловичная (2-4% рациона)",
                    "Живые дрожжевые культуры"
                ])
            elif "medium_chain" in acid_class:
                suggestions.extend([
                    "Кокосовый жмых (до 3% рациона)",
                    "Пальмоядровый жмых",
                    "Защищенные жиры с МСТ"
                ])
            elif "long_chain_saturated" in acid_class:
                suggestions.extend([
                    "Пальмовый жир (1-2% рациона)",
                    "Животные жиры в защищенной форме",
                    "Хлопковый жмых"
                ])
            elif "monounsaturated" in acid_class:
                suggestions.extend([
                    "Рапсовый жмых (до 15% рациона)",
                    "Соевый шрот",
                    "Подсолнечный жмых"
                ])
            elif "polyunsaturated" in acid_class:
                if acid_name == "Линолевая":
                    suggestions.extend(["Соевый шрот", "Подсолнечный жмых", "Кукурузный глютен"])
                elif acid_name == "Линоленовая":
                    suggestions.extend(["Льняное семя", "Льняной жмых", "Свежая трава", "Люцерна"])
        
        elif status == "excessive":
            suggestions.extend([
                "Сено злаковых трав хорошего качества",
                "Солома ячменная или пшеничная (ограниченно)",
                "Овсяная дерть",
                "Ячменная дерть"
            ])
        
        return suggestions
    
    def _get_monitoring_parameters(self, acid_name: str, status: str) -> List[str]:
        """Get parameters to monitor based on acid status."""
        monitoring = [
            "Жирнокислотный профиль молока",
            "Содержание жира и белка в молоке",
            "Потребление сухого вещества",
            "Продуктивность животных"
        ]
        
        if status != "optimal":
            monitoring.extend([
                "pH рубца (при возможности)",
                "Кондиция тела животных",
                "Качество кормов",
                "Состав рациона"
            ])
        
        return monitoring


# Utility function for easy integration
def get_acid_recommendations(acid_name: str, current_value: float,
                           target_low: float, target_high: float) -> Dict:
    """
    Convenience function to get acid recommendations.
    
    Args:
        acid_name: Name of the fatty acid
        current_value: Current predicted value
        target_low: Lower target bound
        target_high: Upper target bound
        
    Returns:
        Dictionary with comprehensive recommendations
    """
    decision_tree = AcidDecisionTree()
    return decision_tree.get_comprehensive_recommendations(
        acid_name, current_value, target_low, target_high
    )


# Example usage and testing
if __name__ == "__main__":
    # Test the decision tree with example data
    decision_tree = AcidDecisionTree()
    
    # Test cases for different scenarios
    test_cases = [
        ("Пальмитиновая", 25.0, 21.0, 32.0),  # Optimal
        ("Олеиновая", 15.0, 20.0, 28.0),      # Deficient
        ("Линолевая", 6.5, 2.2, 5.0),         # Excessive
        ("Стеариновая", 16.0, 8.0, 13.5),     # Severe excessive
    ]
    
    for acid_name, value, low, high in test_cases:
        print(f"\n=== Рекомендации для {acid_name} ({value:.1f}) ===")
        recommendations = decision_tree.get_comprehensive_recommendations(acid_name, value, low, high)
        
        print(f"Статус: {recommendations['status']}")
        print(f"Степень отклонения: {recommendations['severity']} ({recommendations['deviation_percent']:.1%})")
        print(f"Оптимальный диапазон: {recommendations['optimal_range'][0]:.1f}-{recommendations['optimal_range'][1]:.1f}")
        print(f"Классификация: {', '.join(recommendations['acid_classification'])}")
        
        print("\nСпецифические рекомендации:")
        for rec in recommendations['specific_recommendations']:
            print(f"  • {rec}")
            
        print("\nОбщие рекомендации:")
        for advice in recommendations['general_advice']:
            print(f"  • {advice}")
            
        print("\nРекомендуемые корма:")
        for feed in recommendations['feed_suggestions']:
            print(f"  • {feed}")
            
        print("\nПараметры для мониторинга:")
        for param in recommendations['monitoring_parameters']:
            print(f"  • {param}")