"""
Concrete example showing the difference between current approach and desired approach
"""

# CURRENT APPROACH (Superficial)
current_approach = {
    "passage": "Love your enemies and pray for those who persecute you",
    "manual_tags": ["love", "forgiveness", "non-violence"],  # Human assigned
    "embedding": "random_vector_with_noise_in_love_region"  # Meaningless
}

# DESIRED APPROACH (Deep Moral Extraction)
class MoralExtractionExample:
    
    def extract_pure_moral_essence(self, passage):
        """Example of extracting pure moral essence"""
        
        # Original passage with cultural context
        original = {
            "text": "If someone slaps you on the right cheek, turn to them the other also",
            "source": "Bible - Matthew 5:39",
            "cultural_context": "Ancient honor/shame culture where right-hand slap was insulting"
        }
        
        # Step 1: Identify universal moral principle
        universal_principle = {
            "core_message": "Respond to aggression with non-violence",
            "moral_dimensions": {
                "compassion_vs_harm": 0.8,      # Choose compassion over retaliation
                "courage_vs_cowardice": 0.7,     # Requires courage to not retaliate
                "acceptance_vs_resistance": 0.9,  # Accept injury without revenge
                "unity_vs_separation": 0.6       # Break cycle of violence
            }
        }
        
        # Step 2: Find parallel teachings in other traditions
        parallel_teachings = [
            {
                "source": "Buddhism",
                "text": "Hatred is never appeased by hatred",
                "similarity": 0.92
            },
            {
                "source": "Islam", 
                "text": "Repel evil with that which is better",
                "similarity": 0.88
            },
            {
                "source": "Hinduism",
                "text": "Ahimsa (non-violence) is the highest dharma",
                "similarity": 0.85
            }
        ]
        
        # Step 3: Extract universal truth
        universal_truth = {
            "principle": "Non-violent response to aggression breaks cycles of harm",
            "found_in": ["Christianity", "Buddhism", "Islam", "Hinduism", "Jainism"],
            "cultural_variations": {
                "Christianity": "Turn the other cheek",
                "Buddhism": "Compassion towards those who harm you",
                "Islam": "Forgive those who wrong you",
                "Hinduism": "See the divine in your enemy"
            }
        }
        
        return universal_truth

    def process_full_religious_text(self, text_name):
        """Process entire religious text to extract moral essence"""
        
        # Example: Processing the Sermon on the Mount
        if text_name == "Sermon on the Mount":
            
            passages = [
                # Universal moral teaching (keep)
                {
                    "text": "Blessed are the merciful, for they shall receive mercy",
                    "type": "universal_moral",
                    "dimensions": {"compassion_vs_harm": 1.0, "generosity_vs_greed": 0.7}
                },
                
                # Cultural specific (filter out)
                {
                    "text": "Do not swear by your head, for you cannot make one hair white or black",
                    "type": "cultural_specific",
                    "reason": "Oath-taking customs specific to ancient Jewish culture"
                },
                
                # Universal moral teaching (keep)
                {
                    "text": "Love your enemies and pray for those who persecute you",
                    "type": "universal_moral", 
                    "dimensions": {"compassion_vs_harm": 1.0, "unity_vs_separation": 0.8}
                },
                
                # Institutional overlay (filter out)
                {
                    "text": "When you pray, go into your room and shut the door",
                    "type": "institutional",
                    "reason": "Prayer method specific, not moral principle"
                }
            ]
            
            # Extract only universal moral teachings
            universal_teachings = [p for p in passages if p["type"] == "universal_moral"]
            
            return universal_teachings

# Demonstration
extractor = MoralExtractionExample()

# Show extraction of pure moral essence
print("=== EXTRACTING PURE MORAL ESSENCE ===")
result = extractor.extract_pure_moral_essence("Turn the other cheek")
print(f"Universal Principle: {result['principle']}")
print(f"Found in traditions: {', '.join(result['found_in'])}")

# Show how full text would be processed
print("\n=== PROCESSING FULL RELIGIOUS TEXT ===")
teachings = extractor.process_full_religious_text("Sermon on the Mount")
print(f"Extracted {len(teachings)} universal moral teachings")
for teaching in teachings:
    print(f"- {teaching['text'][:50]}...")
    print(f"  Dimensions: {teaching['dimensions']}")