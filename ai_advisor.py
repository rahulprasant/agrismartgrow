import os
import json
from datetime import datetime
from typing import List, Dict, Any

# Import based on available AI service
try:
    from google import genai
    from google.genai import types
    USE_GEMINI = True
except ImportError:
    USE_GEMINI = False
    
if not USE_GEMINI:
    try:
        from openai import OpenAI
        USE_OPENAI = True
    except ImportError:
        USE_OPENAI = False

class AIAdvisor:
    def __init__(self):
        self.advice_history = []
        self.crop_database = self._initialize_crop_database()
        
        # Initialize AI client
        if USE_GEMINI:
            api_key = os.getenv("GEMINI_API_KEY", "demo_key")
            self.client = genai.Client(api_key=api_key)
            self.ai_service = "gemini"
        elif USE_OPENAI:
            api_key = os.getenv("OPENAI_API_KEY", "demo_key")
            self.client = OpenAI(api_key=api_key)
            self.ai_service = "openai"
        else:
            self.client = None
            self.ai_service = "mock"
        
        self.load_advice_history()
    
    def _initialize_crop_database(self):
        """Initialize crop database with characteristics"""
        return {
            'Wheat': {
                'growing_season': '120-150 days',
                'water_requirement': 'Medium (450-650mm)',
                'soil_preference': 'Loam, well-drained',
                'temperature_range': '15-25°C',
                'market_value': 250,  # $/ton
                'typical_yield': 3.5,  # tons/ha
                'disease_resistance': 'Medium',
                'climate_zones': ['Temperate', 'Mediterranean']
            },
            'Corn': {
                'growing_season': '100-120 days',
                'water_requirement': 'High (500-800mm)',
                'soil_preference': 'Rich loam, well-drained',
                'temperature_range': '20-30°C',
                'market_value': 200,
                'typical_yield': 5.5,
                'disease_resistance': 'Medium',
                'climate_zones': ['Subtropical', 'Temperate']
            },
            'Rice': {
                'growing_season': '120-180 days',
                'water_requirement': 'Very High (1000-2000mm)',
                'soil_preference': 'Clay, flooded conditions',
                'temperature_range': '20-35°C',
                'market_value': 400,
                'typical_yield': 4.0,
                'disease_resistance': 'Low',
                'climate_zones': ['Tropical', 'Subtropical']
            },
            'Soybeans': {
                'growing_season': '90-120 days',
                'water_requirement': 'Medium (450-700mm)',
                'soil_preference': 'Well-drained loam',
                'temperature_range': '20-30°C',
                'market_value': 500,
                'typical_yield': 2.8,
                'disease_resistance': 'Medium',
                'climate_zones': ['Temperate', 'Subtropical']
            },
            'Tomatoes': {
                'growing_season': '75-100 days',
                'water_requirement': 'Medium-High (400-600mm)',
                'soil_preference': 'Rich, well-drained',
                'temperature_range': '18-24°C',
                'market_value': 800,
                'typical_yield': 40.0,
                'disease_resistance': 'Low',
                'climate_zones': ['Mediterranean', 'Temperate']
            },
            'Potatoes': {
                'growing_season': '70-120 days',
                'water_requirement': 'Medium (400-600mm)',
                'soil_preference': 'Loose, well-drained',
                'temperature_range': '15-20°C',
                'market_value': 300,
                'typical_yield': 25.0,
                'disease_resistance': 'Medium',
                'climate_zones': ['Temperate', 'Mediterranean']
            }
        }
    
    def load_advice_history(self):
        """Load advice history from storage"""
        try:
            if os.path.exists('ai_advice_history.json'):
                with open('ai_advice_history.json', 'r') as f:
                    self.advice_history = json.load(f)
        except Exception as e:
            print(f"Error loading advice history: {e}")
            self.advice_history = []
    
    def save_advice_history(self):
        """Save advice history to storage"""
        try:
            with open('ai_advice_history.json', 'w') as f:
                json.dump(self.advice_history, f, indent=2)
        except Exception as e:
            print(f"Error saving advice history: {e}")
    
    def get_crop_recommendations(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Get AI-powered crop recommendations based on context
        """
        try:
            # Prepare context for AI
            prompt = self._create_crop_recommendation_prompt(context)
            
            if self.ai_service == "gemini" and self.client:
                recommendations = self._get_gemini_recommendations(prompt, context)
            elif self.ai_service == "openai" and self.client:
                recommendations = self._get_openai_recommendations(prompt, context)
            else:
                recommendations = self._get_mock_recommendations(context)
            
            # Save to history
            self.advice_history.append({
                'type': 'crop_recommendations',
                'context': context,
                'recommendations': recommendations,
                'timestamp': datetime.now().isoformat()
            })
            self.save_advice_history()
            
            return recommendations
            
        except Exception as e:
            print(f"Error getting crop recommendations: {e}")
            return self._get_mock_recommendations(context)
    
    def _create_crop_recommendation_prompt(self, context: Dict[str, Any]) -> str:
        """Create a detailed prompt for crop recommendations"""
        prompt = f"""
        As an expert agricultural advisor, provide crop recommendations based on the following farm conditions:

        Farm Conditions:
        - Soil Type: {context.get('soil_type', 'Unknown')}
        - Climate Zone: {context.get('climate_zone', 'Unknown')}
        - Available Area: {context.get('area', 0)} hectares
        - Budget: ${context.get('budget', 0)}
        - Experience Level: {context.get('experience', 'Unknown')}
        - Market Focus: {context.get('market_focus', 'Unknown')}
        - Seasonal Preferences: {', '.join(context.get('seasons', []))}
        - Additional Context: {context.get('additional_context', 'None')}

        Please provide 3-5 crop recommendations with:
        1. Crop name and variety
        2. Suitability score (1-10)
        3. Expected yield per hectare
        4. Investment required
        5. Growing season duration
        6. Market price estimate
        7. ROI estimate percentage
        8. Detailed reasoning for recommendation
        9. 3-5 specific growing tips

        Focus on practical, actionable advice for precision farming.
        """
        return prompt
    
    def _get_gemini_recommendations(self, prompt: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get recommendations using Gemini AI"""
        try:
            # Use the newest Gemini model "gemini-2.5-flash" 
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            
            if response.text:
                # Parse AI response and structure it
                return self._parse_ai_response(response.text, context)
            else:
                return self._get_mock_recommendations(context)
                
        except Exception as e:
            print(f"Error with Gemini AI: {e}")
            return self._get_mock_recommendations(context)
    
    def _get_openai_recommendations(self, prompt: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get recommendations using OpenAI"""
        try:
            # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
            # do not change this unless explicitly requested by the user
            response = self.client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are an expert agricultural advisor specializing in precision farming and crop optimization."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=2048
            )
            
            if response.choices[0].message.content:
                return self._parse_ai_response(response.choices[0].message.content, context)
            else:
                return self._get_mock_recommendations(context)
                
        except Exception as e:
            print(f"Error with OpenAI: {e}")
            return self._get_mock_recommendations(context)
    
    def _parse_ai_response(self, ai_text: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Parse AI response into structured recommendations"""
        try:
            recommendations = []
            
            # Simple parsing - in production would use more sophisticated NLP
            lines = ai_text.split('\n')
            current_crop = None
            current_rec = {}
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Look for crop names in our database
                for crop in self.crop_database.keys():
                    if crop.lower() in line.lower() and len(line) < 100:
                        if current_rec and current_crop:
                            recommendations.append(current_rec)
                        
                        current_crop = crop
                        current_rec = {
                            'crop_name': crop,
                            'suitability_score': 8,  # Default, would parse from text
                            'expected_yield': self.crop_database[crop]['typical_yield'],
                            'investment': context.get('budget', 10000) * 0.3,
                            'growing_season': self.crop_database[crop]['growing_season'],
                            'market_price': self.crop_database[crop]['market_value'],
                            'roi_estimate': 25,  # Would calculate based on context
                            'reasoning': f"Suitable for {context.get('soil_type', 'your soil')} and {context.get('climate_zone', 'your climate')}",
                            'growing_tips': []
                        }
                        break
                
                # Extract growing tips
                if current_rec and ('tip' in line.lower() or line.startswith('- ') or line.startswith('• ')):
                    tip = line.replace('- ', '').replace('• ', '').strip()
                    if len(tip) > 10:
                        current_rec['growing_tips'].append(tip)
            
            # Add last recommendation
            if current_rec and current_crop:
                recommendations.append(current_rec)
            
            # If parsing failed, return default recommendations
            if not recommendations:
                return self._get_mock_recommendations(context)
            
            return recommendations[:5]  # Limit to 5 recommendations
            
        except Exception as e:
            print(f"Error parsing AI response: {e}")
            return self._get_mock_recommendations(context)
    
    def _get_mock_recommendations(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate fallback recommendations when AI is unavailable"""
        suitable_crops = []
        
        # Filter crops based on context
        soil_type = context.get('soil_type', '').lower()
        climate_zone = context.get('climate_zone', '')
        budget = context.get('budget', 10000)
        area = context.get('area', 1)
        
        for crop, data in self.crop_database.items():
            suitability = 5  # Base score
            
            # Soil suitability
            if soil_type in data['soil_preference'].lower():
                suitability += 2
            
            # Climate suitability  
            if climate_zone in data['climate_zones']:
                suitability += 2
            
            # Budget suitability
            estimated_cost = area * 2000  # Base cost per hectare
            if estimated_cost <= budget:
                suitability += 1
            
            roi = ((data['typical_yield'] * data['market_value']) - estimated_cost) / estimated_cost * 100
            
            suitable_crops.append({
                'crop_name': crop,
                'suitability_score': min(10, suitability),
                'expected_yield': data['typical_yield'],
                'investment': estimated_cost,
                'growing_season': data['growing_season'],
                'market_price': data['market_value'],
                'roi_estimate': max(0, roi),
                'reasoning': f"Good match for {soil_type} soil in {climate_zone} climate zone. Expected yield of {data['typical_yield']} tons/ha with market value of ${data['market_value']}/ton.",
                'growing_tips': [
                    f"Plant during optimal season: {data['growing_season']}",
                    f"Ensure adequate water supply: {data['water_requirement']}",
                    f"Maintain soil temperature between {data['temperature_range']}",
                    "Monitor for common pests and diseases in your region",
                    "Use precision farming techniques for optimal yield"
                ]
            })
        
        # Sort by suitability score
        suitable_crops.sort(key=lambda x: x['suitability_score'], reverse=True)
        
        return suitable_crops[:4]  # Return top 4 recommendations
    
    def diagnose_problem(self, problem_data: Dict[str, Any]) -> Dict[str, Any]:
        """Diagnose crop problems using AI"""
        try:
            prompt = f"""
            As an expert plant pathologist and agricultural consultant, diagnose the following crop problem:

            Problem Details:
            - Crop: {problem_data.get('crop_name', 'Unknown')}
            - Problem Type: {problem_data.get('problem_type', 'Unknown')}
            - Severity: {problem_data.get('severity', 'Unknown')}
            - Affected Area: {problem_data.get('affected_area', 0)}%
            - Symptoms: {problem_data.get('symptoms', 'None described')}
            - Environmental Factors: {problem_data.get('environmental_factors', 'None described')}

            Please provide:
            1. Most likely cause
            2. Confidence level (percentage)
            3. Treatment recommendations
            4. Prevention tips for future
            5. Urgency level (Low/Medium/High/Critical)
            """
            
            if self.ai_service == "gemini" and self.client:
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )
                diagnosis_text = response.text if response.text else ""
            elif self.ai_service == "openai" and self.client:
                # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
                # do not change this unless explicitly requested by the user
                response = self.client.chat.completions.create(
                    model="gpt-5",
                    messages=[
                        {"role": "system", "content": "You are an expert plant pathologist and agricultural consultant."},
                        {"role": "user", "content": prompt}
                    ],
                    max_completion_tokens=1024
                )
                diagnosis_text = response.choices[0].message.content
            else:
                diagnosis_text = ""
            
            # Parse diagnosis or provide fallback
            if diagnosis_text:
                diagnosis = self._parse_diagnosis(diagnosis_text, problem_data)
            else:
                diagnosis = self._get_mock_diagnosis(problem_data)
            
            # Save to history
            self.advice_history.append({
                'type': 'problem_diagnosis',
                'problem_data': problem_data,
                'diagnosis': diagnosis,
                'timestamp': datetime.now().isoformat()
            })
            self.save_advice_history()
            
            return diagnosis
            
        except Exception as e:
            print(f"Error diagnosing problem: {e}")
            return self._get_mock_diagnosis(problem_data)
    
    def _parse_diagnosis(self, diagnosis_text: str, problem_data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse AI diagnosis response"""
        try:
            # Simple parsing - would use NLP in production
            lines = [line.strip() for line in diagnosis_text.split('\n') if line.strip()]
            
            diagnosis = {
                'likely_cause': 'Unknown',
                'confidence': 70,
                'treatment_recommendations': [],
                'prevention_tips': [],
                'urgency_level': 'Medium'
            }
            
            # Extract information from text
            for line in lines:
                line_lower = line.lower()
                
                if 'cause' in line_lower and len(line) < 200:
                    diagnosis['likely_cause'] = line.split(':')[-1].strip()
                
                if 'confidence' in line_lower:
                    # Extract percentage
                    import re
                    match = re.search(r'(\d+)%', line)
                    if match:
                        diagnosis['confidence'] = int(match.group(1))
                
                if 'treatment' in line_lower or 'recommend' in line_lower:
                    if ':' in line:
                        treatment = line.split(':', 1)[-1].strip()
                        if len(treatment) > 10:
                            diagnosis['treatment_recommendations'].append(treatment)
                
                if 'prevent' in line_lower or 'avoid' in line_lower:
                    if ':' in line:
                        prevention = line.split(':', 1)[-1].strip()
                        if len(prevention) > 10:
                            diagnosis['prevention_tips'].append(prevention)
                
                if 'urgency' in line_lower or 'priority' in line_lower:
                    for level in ['critical', 'high', 'medium', 'low']:
                        if level in line_lower:
                            diagnosis['urgency_level'] = level.title()
                            break
            
            return diagnosis
            
        except Exception as e:
            print(f"Error parsing diagnosis: {e}")
            return self._get_mock_diagnosis(problem_data)
    
    def _get_mock_diagnosis(self, problem_data: Dict[str, Any]) -> Dict[str, Any]:
        """Provide fallback diagnosis when AI is unavailable"""
        problem_type = problem_data.get('problem_type', '').lower()
        severity = problem_data.get('severity', 'Medium')
        
        diagnoses = {
            'disease': {
                'likely_cause': 'Fungal infection due to high humidity conditions',
                'confidence': 75,
                'treatment_recommendations': [
                    'Apply copper-based fungicide early morning or evening',
                    'Improve air circulation around plants',
                    'Remove and destroy infected plant material',
                    'Reduce irrigation frequency if soil is waterlogged'
                ],
                'prevention_tips': [
                    'Ensure proper plant spacing for air circulation',
                    'Water at soil level to avoid wetting leaves',
                    'Rotate crops to break disease cycles',
                    'Use disease-resistant varieties when available'
                ],
                'urgency_level': 'High' if severity in ['Severe', 'Critical'] else 'Medium'
            },
            'pest': {
                'likely_cause': 'Insect infestation, likely aphids or caterpillars',
                'confidence': 80,
                'treatment_recommendations': [
                    'Apply organic neem oil or insecticidal soap',
                    'Introduce beneficial insects like ladybugs',
                    'Use pheromone traps for monitoring',
                    'Consider targeted insecticide if infestation is severe'
                ],
                'prevention_tips': [
                    'Regular scouting and early detection',
                    'Maintain beneficial insect habitat',
                    'Use row covers during vulnerable growth stages',
                    'Practice crop rotation to disrupt pest cycles'
                ],
                'urgency_level': 'High' if severity in ['Severe', 'Critical'] else 'Medium'
            },
            'nutrient deficiency': {
                'likely_cause': 'Nitrogen or phosphorus deficiency based on symptoms',
                'confidence': 85,
                'treatment_recommendations': [
                    'Apply balanced NPK fertilizer',
                    'Consider foliar feeding for quick uptake',
                    'Test soil pH and adjust if necessary',
                    'Add organic matter to improve nutrient availability'
                ],
                'prevention_tips': [
                    'Regular soil testing every 2-3 years',
                    'Use slow-release fertilizers',
                    'Monitor plant tissue nutrients',
                    'Maintain proper soil pH (6.0-7.0 for most crops)'
                ],
                'urgency_level': 'Medium'
            }
        }
        
        return diagnoses.get(problem_type, diagnoses['disease'])
    
    def get_optimization_advice(self, optimization_request: Dict[str, Any]) -> Dict[str, Any]:
        """Get AI-powered optimization advice"""
        try:
            area = optimization_request.get('area', '')
            current_practices = optimization_request.get('current_practices', '')
            goals = optimization_request.get('goals', '')
            
            prompt = f"""
            As a precision agriculture consultant, provide optimization advice for:

            Optimization Area: {area}
            Current Practices: {current_practices}
            Goals: {goals}

            Please provide:
            1. Specific recommendations for improvement
            2. Step-by-step implementation plan
            3. Expected benefits and outcomes
            4. Potential risks and mitigation strategies
            5. Technology or tools that could help
            """
            
            if self.ai_service == "gemini" and self.client:
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )
                advice_text = response.text if response.text else ""
            elif self.ai_service == "openai" and self.client:
                # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
                # do not change this unless explicitly requested by the user
                response = self.client.chat.completions.create(
                    model="gpt-5",
                    messages=[
                        {"role": "system", "content": "You are a precision agriculture consultant specializing in farm optimization."},
                        {"role": "user", "content": prompt}
                    ],
                    max_completion_tokens=1536
                )
                advice_text = response.choices[0].message.content
            else:
                advice_text = ""
            
            # Parse advice or provide fallback
            if advice_text:
                advice = self._parse_optimization_advice(advice_text, area)
            else:
                advice = self._get_mock_optimization_advice(area, current_practices, goals)
            
            # Save to history
            self.advice_history.append({
                'type': 'optimization_advice',
                'request': optimization_request,
                'advice': advice,
                'timestamp': datetime.now().isoformat()
            })
            self.save_advice_history()
            
            return advice
            
        except Exception as e:
            print(f"Error getting optimization advice: {e}")
            return self._get_mock_optimization_advice(area, current_practices, goals)
    
    def _parse_optimization_advice(self, advice_text: str, area: str) -> Dict[str, Any]:
        """Parse optimization advice from AI response"""
        try:
            lines = [line.strip() for line in advice_text.split('\n') if line.strip()]
            
            advice = {
                'recommendations': [],
                'implementation_steps': [],
                'expected_benefits': [],
                'potential_risks': []
            }
            
            current_section = None
            
            for line in lines:
                line_lower = line.lower()
                
                # Identify sections
                if 'recommend' in line_lower:
                    current_section = 'recommendations'
                elif 'implement' in line_lower or 'step' in line_lower:
                    current_section = 'implementation_steps'
                elif 'benefit' in line_lower or 'outcome' in line_lower:
                    current_section = 'expected_benefits'
                elif 'risk' in line_lower:
                    current_section = 'potential_risks'
                
                # Add content to appropriate section
                if current_section and (line.startswith('- ') or line.startswith('• ') or line.startswith(('1.', '2.', '3.', '4.', '5.'))):
                    content = line.lstrip('- •123456789. ').strip()
                    if len(content) > 10:
                        advice[current_section].append(content)
            
            return advice
            
        except Exception as e:
            print(f"Error parsing optimization advice: {e}")
            return self._get_mock_optimization_advice(area, '', '')
    
    def _get_mock_optimization_advice(self, area: str, current_practices: str, goals: str) -> Dict[str, Any]:
        """Provide fallback optimization advice"""
        advice_templates = {
            'Water Usage': {
                'recommendations': [
                    'Install soil moisture sensors for precise irrigation timing',
                    'Upgrade to drip irrigation system for better water efficiency',
                    'Implement deficit irrigation strategies during non-critical growth stages',
                    'Use mulching to reduce evaporation losses'
                ],
                'implementation_steps': [
                    'Conduct water audit to establish baseline usage',
                    'Install moisture monitoring equipment in key fields',
                    'Train staff on new irrigation protocols',
                    'Monitor and adjust based on crop response'
                ],
                'expected_benefits': [
                    'Reduce water consumption by 20-30%',
                    'Improve crop yield and quality',
                    'Lower irrigation costs',
                    'Better drought resilience'
                ],
                'potential_risks': [
                    'Initial investment in new equipment',
                    'Learning curve for new irrigation methods',
                    'Potential for under-watering if not monitored properly'
                ]
            },
            'Fertilizer Application': {
                'recommendations': [
                    'Implement variable rate application based on soil testing',
                    'Use slow-release fertilizers to reduce leaching',
                    'Apply fertilizer in split doses for better uptake',
                    'Consider organic amendments to improve soil health'
                ],
                'implementation_steps': [
                    'Conduct comprehensive soil testing across all fields',
                    'Create fertilizer prescription maps',
                    'Upgrade application equipment for variable rates',
                    'Train operators on precision application techniques'
                ],
                'expected_benefits': [
                    'Reduce fertilizer costs by 15-25%',
                    'Improve nutrient use efficiency',
                    'Minimize environmental impact',
                    'Optimize crop nutrition for better yields'
                ],
                'potential_risks': [
                    'Cost of precision application equipment',
                    'Complexity of managing variable rate applications',
                    'Need for regular soil monitoring'
                ]
            }
        }
        
        return advice_templates.get(area, advice_templates['Water Usage'])
