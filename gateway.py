from fastapi import FastAPI, Request, Response
from classifier import classify_request
from illusion import generate_illusion
from canary import init_canary_db
from fastapi.responses import StreamingResponse
from tarpit import slow_stream_sink

app = FastAPI(title="Axion Deception Gateway")
init_canary_db()

@app.api_route("/{full_path:path}", methods=["GET", "POST"])
async def trap_everything(full_path: str, request: Request):
        query_string = str(request.query_params)
        attack_type = classify_request(full_path, query_string)

        attacker_ip = request.client.host
        print(f"\n [TRAP TRIGGERED] IP: {attacker_ip}")
        print(f"   └── Path: /{full_path}")
        print(f"   └── Classified As: {attack_type}")
        
        # Generate the deception payload
        body, status_code, media_type = generate_illusion(attack_type, full_path, attacker_ip)
        # Return a realistic HTTP response with realistic server headers
        if attack_type in ["SQL_INJECTION", "SECRET_PROBE", "PATH_TRAVERSAL"]:
            print(f"[TARPIT ACTIVATED] Slow-streaming response to {attacker_ip}...")
            return StreamingResponse(
                slow_stream_sink(body, delay_seconds=1.0),
                status_code=status_code,
                media_type=media_type,
                headers={
                    "Server": "Apache/2.4.52 (Ubuntu)",
                    "X-Powered-By": "PHP/8.1.2"
                }
            )
        #Fallback standard response for normal traffic
        return Response(content=body, status_code=status_code, media_type=media_type)