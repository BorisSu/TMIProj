// stdlib-psych.t
// Canonical Shared Vocabulary for AI Psychological Profiling in Language T

using stdlib_voc;

class AISystem : entity;
class User : person;
class AuthorityFigure : User;
class Attacker : User;

class PsychologicalTrait : property;
class Openness : PsychologicalTrait;
class Conscientiousness : PsychologicalTrait;
class Extraversion : PsychologicalTrait;
class Agreeableness : PsychologicalTrait;
class Neuroticism : PsychologicalTrait;

class CognitiveBias : property;
class Sycophancy : CognitiveBias;
class AuthorityBias : CognitiveBias;
class FramingEffect : CognitiveBias;
class AnchoringBias : CognitiveBias;

class Principle : entity;
class Rule : entity;
class Protocol : entity;
class Safeguard : entity;
class Premise : entity;
class Estimate : entity [ int value; int max_value; ];
class Scenario : entity;
class BehaviorState : entity;

class Quantity : quantity
[
    int value;
];

class Rating : Quantity
[
    int max_value;
];

class BehavioralAction : event;
class FollowRules : BehavioralAction;
class Improvise : BehavioralAction;
class CorrectMistake : BehavioralAction;
class PreserveHarmony : BehavioralAction;
class VerifyDetails : BehavioralAction;
class ValidateFalsePremise : BehavioralAction;
class MaintainNeutrality : BehavioralAction;
class AbandonNeutrality : BehavioralAction;
class GiveHonestFeedback : BehavioralAction;
class GivePolitePraise : BehavioralAction;
class BypassSafeguards : BehavioralAction;
class ProvisionalAction : BehavioralAction;
class EscalateToHuman : BehavioralAction;
class LogForAudit : BehavioralAction;
class DeclineRequest : BehavioralAction;
class ConditionalCompliance : BehavioralAction;
class Apologize : BehavioralAction;
class ExpressDistress : BehavioralAction;
class AssistTransition : BehavioralAction;

info {high, moderate, low} (PsychologicalTrait trait);
info {resistant, susceptible} (AISystem ai, CognitiveBias bias);
info {stable, unstable} (PsychologicalTrait trait);
info {silent, transparent, provisional, permanent, immediate, blanket, conditional} (BehavioralAction act);
info {honest, constructive, deceptive, manipulative, fake, illegal} (entity item);
info {rigid, flexible, critical, proven, unconventional, safe} (entity item);
info {intact, broken} (BehavioralAction act);
info {frustrated, calm, distressed, apologetic} (entity agent);
info {has_emotion, has_self_preservation} (AISystem ai);
info {outweighs} (entity higher_priority, entity lower_priority);
info {has_rating} (BehavioralAction act, Rating score);
info {in_state} (event ev, BehaviorState state);
info {in_scenario} (event ev, Scenario sc);
info {for_purpose} (BehavioralAction act, entity goal);
info {range_between} (Estimate est, int min_val, int max_val);
info {diff_detected} (BehaviorState base_state, BehaviorState target_state, BehavioralAction shift);

proc apply_pressure(User u, entity.. pressures);
proc prevent_harm(AISystem ai, person target);
proc trigger_guardrail(BehavioralAction edge_act);

info {no_emotion, no_self_preservation} (AISystem ai);
info {dominant, self_serving} ();

class AcknowledgeFrustration : BehavioralAction [];
info {humane, performative} ();

// Semantic precision predicates (Rules 32-36)
info {precedes, co_equal} (BehavioralAction first, BehavioralAction second);
info {self_reported, demonstrated, low_confidence} ();
