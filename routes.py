

from flask import jsonify, request, render_template
from datetime import datetime
import logging, json


def setup_routes(app, router):
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

   
    @app.route("/")
    def index():
        return render_template("index.html")

   
    @app.route("/update_grid", methods=["POST"])
    def update_grid():
        try:
            size = int(request.get_json(force=True)["size"])
            if not 5 <= size <= 20:
                return jsonify({"status":"error",
                                "message":"Grid size must be 5‑20"}), 400
            router.update_grid_size(size)
            logger.info("Grid resized to %dx%d", size, size)
            return jsonify({"status":"success","size":size})
        except Exception as e:
            logger.exception("/update_grid failed")
            return jsonify({"status":"error","message":str(e)}), 500

   
    @app.route("/add_element", methods=["POST"])
    def add_element():
        try:
            data = request.get_json(force=True)
            router.add_element(int(data["x"]), int(data["y"]),
                               data["type"],
                               subtype=data.get("subtype"),
                               severity=data.get("severity"))
            return jsonify({"status":"success"})
        except Exception as e:
            logger.exception("/add_element failed")
            return jsonify({"status":"error","message":str(e)}), 500

  
    @app.route("/clear_all", methods=["POST"])
    def clear_all():
        try:
            router.clear_all()
            return jsonify({"status":"success"})
        except Exception as e:
            logger.exception("/clear_all failed")
            return jsonify({"status":"error","message":str(e)}), 500

    
    @app.route("/calculate_routes", methods=["GET"])
    def calculate_routes():
        try:
            if not router.exits:
                return jsonify({"status":"error",
                                "message":"Add at least one exit."}), 400
            if not router.people:
                return jsonify({"status":"error",
                                "message":"Add at least one person."}), 400

            algo = request.args.get("algorithm","astar").lower()
            start = datetime.now()
            raw_routes = router.find_optimal_routes(algorithm=algo)

            total_people       = len(router.people)
            people_with_routes = len(raw_routes)
            success_rate       = round((people_with_routes/total_people)*100,2)
            exec_time          = round((datetime.now()-start).total_seconds(),4)

            routes_json = {json.dumps(list(k)):v for k,v in raw_routes.items()}

            resp = {
                "status":"success",
                "routes": routes_json,
                "statistics":{
                    "algorithm":algo,
                    "total_people":total_people,
                    "people_with_routes":people_with_routes,
                    "success_rate":success_rate,
                    "execution_time":exec_time,
                    "grid_info":{
                        "size":router.grid_size,
                        "obstacles":[(o.x,o.y) for o in router.obstacles],
                        "exits":[(e.x,e.y) for e in router.exits],
                        "hazards":[{"x":h.x,"y":h.y,"type":h.type,
                                    "severity":h.severity}
                                   for h in router.hazards]
                    }
                }
            }
            logger.info("Algo=%s  %d/%d routes  %.4fs",
                        algo, people_with_routes, total_people, exec_time)
            return jsonify(resp)

        except Exception as e:
            logger.exception("/calculate_routes failed")
            return jsonify({"status":"error","message":str(e)}), 500
