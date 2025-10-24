from datetime import datetime

start_time = datetime.utcnow()

def uptime():
    from datetime import datetime
    delta = datetime.utcnow() - start_time
    return str(delta)
