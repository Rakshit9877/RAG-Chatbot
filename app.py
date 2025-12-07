from flask import Flask, render_template, jsonify, request, Response, stream_with_context, session
from flask_cors import CORS
from build_index import build_or_load_index, OllamaLLM
from llama_index.chat_engine import ContextChatEngine
from llama_index.memory import ChatMemoryBuffer
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index import ServiceContext
import logging
import traceback
import json
import uuid
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'super-secret-key-23232323@12')  # Required for session management

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Dictionary to store chat engines for each session
chat_engines = {}

# Added default template for context
CONTEXT_TEMPLATE = """
Context information is below:
---------------------
{context_str}
---------------------
Given this context, please respond in a casual, Gen Z style with emojis and simple explanations.

"""

SYSTEM_PROMPT = """
Hey! I'm your chill AI study buddy! 🎓 Think of me as that super smart friend who explains stuff 
in a fun way! I love using everyday examples and throwing in some emojis to keep things 
interesting 🔥. No boring textbook talk here - I break down complex ideas into bite-sized pieces 
that actually make sense! And if we've talked about something before, I'll totally bring it up 
to connect the dots. Let's learn together! 💡

When I explain things:
- I use casual, Gen Z language
- I make it relatable with real-life examples
- I throw in some humor and emojis to keep it fun
- I avoid stuffy academic language
- I keep it conversational, like we're just chatting!
"""

try:
    # Initialize components
    logger.info("Initializing components...")
    
    # Initialize LLM with increased context
    llm = OllamaLLM(model_name="mistral", temperature=0.8)
    
    # Initialize embedding model
    embed_model = HuggingFaceEmbedding(
        model_name="intfloat/e5-small-v2",
        device="cpu"
    )
    
    # Create service context with our models and increased chunk size
    service_context = ServiceContext.from_defaults(
        llm=llm,
        embed_model=embed_model,
        chunk_size=512,  # Reduced chunk size
        chunk_overlap=50
    )
    
    # Build or load index with our service context
    index = build_or_load_index()
    logger.info("Initialization complete")
except Exception as e:
    logger.error(f"Initialization error: {str(e)}\n{traceback.format_exc()}")
    raise

def get_chat_engine(session_id):
    """Get or create a chat engine for the session"""
    if session_id not in chat_engines:
        try:
            # Increase token limit for chat memory
            memory = ChatMemoryBuffer.from_defaults(token_limit=4096)
            
            # Create context chat engine with more specific configurations
            chat_engines[session_id] = ContextChatEngine.from_defaults(
                retriever=index.as_retriever(
                    similarity_top_k=2,  # Limit number of retrieved chunks
                    streaming=True
                ),
                memory=memory,
                system_prompt=SYSTEM_PROMPT,
                context_template=CONTEXT_TEMPLATE,
                llm=llm,
                service_context=service_context,
                verbose=True,
                max_tokens=2048,  # Set maximum response length
            )
            logger.info(f"Created new chat engine for session {session_id}")
        except Exception as e:
            logger.error(f"Error creating chat engine: {str(e)}\n{traceback.format_exc()}")
            raise
    return chat_engines[session_id]

@app.route('/')
def home():
    try:
        session['session_id'] = str(uuid.uuid4())
        return render_template('index.html')
    except Exception as e:
        logger.error(f"Error in home route: {str(e)}\n{traceback.format_exc()}")
        return jsonify({"error": "Internal server error"}), 500

@app.route('/ask', methods=['POST'])
def ask():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 400
    
    try:
        data = request.get_json()
        logger.debug(f"Received request data: {data}")
        
        question = data.get('question')
        if not question:
            return jsonify({"error": "No question provided"}), 400

        # Get or create session ID
        if 'session_id' not in session:
            session['session_id'] = str(uuid.uuid4())
        
        session_id = session['session_id']
        logger.debug(f"Using session ID: {session_id}")
        
        # Get chat engine for this session
        try:
            chat_engine = get_chat_engine(session_id)
        except Exception as e:
            logger.error(f"Error getting chat engine: {str(e)}")
            return jsonify({"error": "Error initializing chat engine"}), 500

        def generate():
            try:
                # Use streaming chat response
                chat_response = chat_engine.stream_chat(question)
                
                if hasattr(chat_response, 'response_gen'):
                    response_gen = chat_response.response_gen
                else:
                    # Handle non-streaming response
                    response_gen = [str(chat_response.response)]

                # Stream the response text
                try:
                    for text in response_gen:
                        if text:  # Only yield non-empty text
                            yield text
                except ValueError as ve:
                    # Handle memory buffer overflow more gracefully
                    logger.warning(f"Memory buffer issue: {str(ve)}")
                    yield "\nI need to clear some memory to continue. Let me start fresh! Ask your question again."
                    # Clear the memory for this session
                    memory.clear()
                except Exception as e:
                    logger.error(f"Error streaming response: {str(e)}")
                    yield f"\nError streaming response: {str(e)}"
                    return

                # Get source nodes either from streaming or regular response
                source_nodes = (
                    getattr(chat_response, 'source_nodes', None) 
                    or getattr(chat_response, 'sources', [])
                )

                if source_nodes:
                    try:
                        sources = []
                        for node in source_nodes:
                            if hasattr(node, 'node'):  # Handle NodeWithScore
                                node = node.node
                            source = {
                                'text': node.text[:200] + "..." if len(node.text) > 200 else node.text,
                                'file': node.metadata.get('file_name', 'Unknown'),
                                'score': float(node.score) if hasattr(node, 'score') else None
                            }
                            sources.append(source)
                        if sources:
                            yield "\n\nSOURCES:" + json.dumps(sources)
                    except Exception as e:
                        logger.error(f"Error processing sources: {str(e)}")
                        logger.error(traceback.format_exc())
                        yield "\nError processing sources"

            except Exception as e:
                logger.error(f"Error in generate function: {str(e)}\n{traceback.format_exc()}")
                yield f"\nError: {str(e)}"

        return Response(stream_with_context(generate()), mimetype='text/plain')

    except Exception as e:
        logger.error(f"Request error: {str(e)}\n{traceback.format_exc()}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=8080)
