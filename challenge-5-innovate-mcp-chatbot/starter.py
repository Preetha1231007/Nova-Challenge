"""
Challenge 5: AWS Learning Assistant 🎓
An innovative agent that helps you learn AWS services with personalized tracking!

WHAT IT DOES:
  - 📚 Provides AWS service information and explanations
  - 🧠 Remembers what you've learned (persistent memory)
  - 📊 Tracks your learning progress
  - 💡 Suggests related topics to study next
  - ⚡ Streams responses in real-time
  - 🎯 Creates personalized learning paths
  - 🎮 Interactive quizzes to test knowledge

INNOVATION:
  Complete learning management system with progress tracking, smart suggestions, and gamification!
"""

import os
os.environ["BYPASS_TOOL_CONSENT"] = "true"

import json
from pathlib import Path
from datetime import datetime
from strands.agent import Agent
from strands.tools import tool
from strands.models.bedrock import BedrockModel

MODEL = "us.amazon.nova-pro-v1:0"

# Learning progress storage
LEARNING_FILE = Path("learning_progress.json")


# ============================================================
# Custom Learning Tools
# ============================================================

@tool
def track_learning(service: str, topic: str, notes: str = "") -> str:
    """Track what AWS service/topic you've learned.
    Args:
        service: AWS service name (e.g., 'S3', 'Lambda', 'EC2')
        topic: Specific topic learned (e.g., 'bucket policies', 'event triggers')
        notes: Optional notes about what you learned
    """
    if LEARNING_FILE.exists():
        with open(LEARNING_FILE, 'r') as f:
            progress = json.load(f)
    else:
        progress = {"services": {}, "total_topics": 0, "last_updated": ""}
    
    if service not in progress["services"]:
        progress["services"][service] = []
    
    progress["services"][service].append({
        "topic": topic,
        "notes": notes,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    })
    progress["total_topics"] = sum(len(topics) for topics in progress["services"].values())
    progress["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    with open(LEARNING_FILE, 'w') as f:
        json.dump(progress, f, indent=2)
    
    return f"✅ Tracked learning: {service} - {topic}\n📊 Total topics learned: {progress['total_topics']}"


@tool
def view_progress(service: str = "") -> str:
    """View your learning progress.
    Args:
        service: Optional - specific service to view, or leave empty for all progress
    """
    if not LEARNING_FILE.exists():
        return "📚 No learning progress yet. Start learning and track your progress!"
    
    with open(LEARNING_FILE, 'r') as f:
        progress = json.load(f)
    
    if not progress["services"]:
        return "📚 No learning progress yet. Start learning and track your progress!"
    
    if service:
        if service in progress["services"]:
            topics = progress["services"][service]
            result = f"📖 {service} Learning Progress ({len(topics)} topics):\n\n"
            for i, item in enumerate(topics, 1):
                result += f"{i}. {item['topic']}\n"
                if item['notes']:
                    result += f"   Notes: {item['notes']}\n"
                result += f"   Date: {item['date']}\n\n"
            return result
        else:
            return f"❌ No progress found for {service}"
    else:
        result = f"📊 Overall Learning Progress\n"
        result += f"Total Topics Learned: {progress['total_topics']}\n"
        result += f"Last Updated: {progress['last_updated']}\n\n"
        result += "Services Studied:\n"
        for svc, topics in progress["services"].items():
            result += f"  • {svc}: {len(topics)} topics\n"
        return result


@tool
def suggest_next_topic(current_service: str) -> str:
    """Get suggestions for related AWS topics to learn next.
    Args:
        current_service: The AWS service you're currently learning
    """
    suggestions = {
        "S3": ["S3 Lifecycle Policies", "S3 Replication", "S3 Event Notifications", "CloudFront with S3", "S3 Transfer Acceleration"],
        "Lambda": ["Lambda Layers", "Lambda@Edge", "Step Functions", "EventBridge with Lambda", "Lambda Destinations"],
        "EC2": ["Auto Scaling Groups", "Load Balancers", "EC2 Instance Types", "EBS Volumes", "EC2 Placement Groups"],
        "DynamoDB": ["DynamoDB Streams", "Global Tables", "DAX", "DynamoDB Indexes", "DynamoDB Transactions"],
        "RDS": ["RDS Multi-AZ", "Read Replicas", "RDS Proxy", "Aurora", "RDS Backup and Restore"],
        "IAM": ["IAM Policies", "IAM Roles", "Service Control Policies", "Permission Boundaries", "IAM Identity Center"],
        "VPC": ["VPC Peering", "Transit Gateway", "VPC Endpoints", "NAT Gateway", "Security Groups vs NACLs"],
        "CloudFormation": ["CloudFormation StackSets", "Nested Stacks", "CDK", "SAM", "CloudFormation Drift Detection"],
        "ECS": ["ECS Task Definitions", "ECS Services", "Fargate", "ECS Service Discovery", "ECS Auto Scaling"],
        "SNS": ["SNS Topics", "SNS Subscriptions", "SNS Message Filtering", "SNS with SQS", "SNS Mobile Push"],
        "SQS": ["SQS Standard vs FIFO", "Dead Letter Queues", "SQS Long Polling", "SQS Visibility Timeout", "SQS with Lambda"],
        "CloudWatch": ["CloudWatch Metrics", "CloudWatch Alarms", "CloudWatch Logs", "CloudWatch Insights", "CloudWatch Events"],
    }
    
    if current_service in suggestions:
        topics = suggestions[current_service]
        result = f"💡 Suggested next topics for {current_service}:\n\n"
        for i, topic in enumerate(topics, 1):
            result += f"{i}. {topic}\n"
        return result
    else:
        return f"💡 Great choice learning {current_service}! Try exploring related services like IAM for security, CloudWatch for monitoring, or CloudFormation for infrastructure as code."


@tool
def quiz_me(service: str) -> str:
    """Get a quick quiz question about an AWS service.
    Args:
        service: AWS service to quiz on (e.g., 'S3', 'Lambda', 'EC2')
    """
    quizzes = {
        "S3": "❓ Quiz: What are the 4 main S3 storage classes for frequently accessed data?\n(Answer: Standard, Intelligent-Tiering, One Zone-IA, Standard-IA)",
        "Lambda": "❓ Quiz: What is the maximum execution time for a Lambda function?\n(Answer: 15 minutes)",
        "EC2": "❓ Quiz: What's the difference between stopping and terminating an EC2 instance?\n(Answer: Stopping preserves the instance and EBS volumes; terminating deletes them)",
        "DynamoDB": "❓ Quiz: What are the two capacity modes in DynamoDB?\n(Answer: On-Demand and Provisioned)",
        "IAM": "❓ Quiz: What's the principle of least privilege in IAM?\n(Answer: Grant only the minimum permissions needed to perform a task)",
        "VPC": "❓ Quiz: What's the difference between a Security Group and a Network ACL?\n(Answer: Security Groups are stateful and operate at instance level; NACLs are stateless and operate at subnet level)",
        "RDS": "❓ Quiz: What's the difference between Multi-AZ and Read Replicas?\n(Answer: Multi-AZ is for high availability; Read Replicas are for read scalability)",
        "CloudFormation": "❓ Quiz: What format can CloudFormation templates be written in?\n(Answer: JSON or YAML)",
    }
    
    return quizzes.get(service, f"❓ Quiz: What are the main use cases for {service}? Research and track your learning!")


@tool
def get_learning_stats() -> str:
    """Get detailed statistics about your learning journey."""
    if not LEARNING_FILE.exists():
        return "📊 No learning data yet. Start your AWS learning journey today!"
    
    with open(LEARNING_FILE, 'r') as f:
        progress = json.load(f)
    
    if not progress["services"]:
        return "📊 No learning data yet. Start your AWS learning journey today!"
    
    total_services = len(progress["services"])
    total_topics = progress["total_topics"]
    
    # Find most studied service
    most_studied = max(progress["services"].items(), key=lambda x: len(x[1]))
    
    result = f"📊 Your Learning Statistics\n\n"
    result += f"🎯 Total Services Studied: {total_services}\n"
    result += f"📚 Total Topics Learned: {total_topics}\n"
    result += f"⭐ Most Studied Service: {most_studied[0]} ({len(most_studied[1])} topics)\n"
    result += f"📅 Last Updated: {progress['last_updated']}\n\n"
    
    result += "🏆 Keep up the great work! You're building strong AWS knowledge!\n"
    
    return result


@tool
def create_study_plan(goal: str, weeks: int = 4) -> str:
    """Create a personalized AWS study plan.
    Args:
        goal: Your learning goal (e.g., 'Solutions Architect', 'Developer', 'SysOps')
        weeks: Number of weeks for the study plan (default: 4)
    """
    plans = {
        "Solutions Architect": {
            "week1": ["IAM", "S3", "EC2", "VPC"],
            "week2": ["RDS", "DynamoDB", "Route 53", "CloudFront"],
            "week3": ["Lambda", "API Gateway", "SNS", "SQS"],
            "week4": ["CloudFormation", "CloudWatch", "Auto Scaling", "Load Balancers"]
        },
        "Developer": {
            "week1": ["Lambda", "API Gateway", "DynamoDB", "S3"],
            "week2": ["CodeCommit", "CodeBuild", "CodeDeploy", "CodePipeline"],
            "week3": ["SNS", "SQS", "EventBridge", "Step Functions"],
            "week4": ["CloudFormation", "SAM", "X-Ray", "CloudWatch"]
        },
        "SysOps": {
            "week1": ["EC2", "VPC", "EBS", "EFS"],
            "week2": ["CloudWatch", "CloudTrail", "Config", "Systems Manager"],
            "week3": ["Auto Scaling", "Load Balancers", "Route 53", "CloudFront"],
            "week4": ["Backup", "Disaster Recovery", "Cost Optimization", "Security Best Practices"]
        }
    }
    
    goal_key = next((k for k in plans.keys() if k.lower() in goal.lower()), "Solutions Architect")
    plan = plans[goal_key]
    
    result = f"📅 {weeks}-Week Study Plan for {goal_key}\n\n"
    
    for i in range(1, min(weeks + 1, 5)):
        week_key = f"week{i}"
        if week_key in plan:
            result += f"Week {i}:\n"
            for service in plan[week_key]:
                result += f"  • {service}\n"
            result += "\n"
    
    result += "💡 Tip: Track each topic as you learn it to monitor your progress!\n"
    
    return result


# ============================================================
# Streaming Callback
# ============================================================

def stream_callback(**kwargs):
    """Handle streaming events."""
    if "data" in kwargs:
        print(kwargs["data"], end="", flush=True)
    elif "current_tool_use" in kwargs and kwargs["current_tool_use"].get("name"):
        tool_name = kwargs["current_tool_use"]["name"]
        print(f"\n🔧 Using: {tool_name}", flush=True)


# ============================================================
# Main Agent Setup
# ============================================================

print("🚀 Initializing AWS Learning Assistant...")
print("📚 Setting up learning tools...\n")

try:
    # Create Bedrock model
    print("📦 Creating Bedrock model...")
    bedrock_model = BedrockModel(model_id=MODEL)
    
    # Create the agent with all learning tools
    print("🤖 Creating agent with learning tools...")
    agent = Agent(
        model=bedrock_model,
        tools=[track_learning, view_progress, suggest_next_topic, quiz_me, get_learning_stats, create_study_plan],
        callback_handler=stream_callback,
        system_prompt="""You are an AWS Learning Assistant! 🎓

Your mission is to help users learn AWS services effectively. You have access to powerful learning tools:

🎯 Learning Tools:
- track_learning: Record what the user has learned (service, topic, optional notes)
- view_progress: Show learning progress (overall or for specific service)
- suggest_next_topic: Recommend related topics based on current service
- quiz_me: Test knowledge with quiz questions
- get_learning_stats: Show detailed learning statistics
- create_study_plan: Generate personalized study plans for AWS certifications

Guidelines:
1. Provide clear, accurate explanations of AWS services and concepts
2. After explaining a topic, encourage users to track it with track_learning
3. Suggest related topics to create a logical learning path
4. Use quizzes to reinforce learning
5. Celebrate progress and encourage continuous learning
6. Be supportive, educational, and make learning fun with emojis!

When users ask about AWS services:
- Explain the service clearly and concisely
- Mention key features and use cases
- Suggest related services to learn next
- Encourage them to track their learning

Be an enthusiastic learning companion! 🚀"""
    )
    
    print("✅ AWS Learning Assistant Ready!\n")
    
    # Interactive chat loop
    print("🎓 Welcome to your AWS Learning Journey!")
    print("\n💡 Try these commands:")
    print("  • 'Explain what S3 is'")
    print("  • 'What is AWS Lambda used for?'")
    print("  • 'Track that I learned about S3 versioning'")
    print("  • 'Show my progress'")
    print("  • 'Suggest next topics for Lambda'")
    print("  • 'Quiz me on EC2'")
    print("  • 'Show my learning stats'")
    print("  • 'Create a study plan for Solutions Architect'")
    print("\nType 'quit' to exit.\n")
    
    while True:
        try:
            user_input = input("You: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("quit", "exit", "q"):
                print("\n🎓 Keep learning! Your progress is saved. Bye! 👋")
                break
            
            print("\nAssistant: ", end="")
            response = agent(user_input)
            print("\n")
            
        except KeyboardInterrupt:
            print("\n\n🎓 Keep learning! Your progress is saved. Bye! 👋")
            break

except Exception as e:
    print(f"❌ Error: {e}")
    print("\n💡 Make sure you have:")
    print("   - AWS credentials configured (aws configure)")
    print("   - strands-agents package installed")
    print("   - boto3 installed")

print("\n✅ Challenge 5 complete! 🏆")
