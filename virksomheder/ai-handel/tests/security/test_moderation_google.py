"""Google Vision-svar oversættes forsigtigt; fejl ender som tilbageholdt design."""
import io, json, unittest
from moneymaker import moderation_google as G

SAFE = {"adult": "VERY_UNLIKELY", "violence": "VERY_UNLIKELY", "racy": "UNLIKELY"}


def resp(**r):
    r.setdefault("safeSearchAnnotation", SAFE)
    return {"responses": [r]}


class Interpret(unittest.TestCase):
    def test_clear(self):
        self.assertEqual(G.interpret(resp()), {"status": "clear", "logos": [], "persons": 0})

    def test_logo_and_faces(self):
        r = G.interpret(resp(logoAnnotations=[{"description": "Nike", "score": 0.9}, {"description": "Støj", "score": 0.2}],
                             faceAnnotations=[{}, {}]))
        self.assertEqual(r, {"status": "clear", "logos": ["Nike"], "persons": 2})

    def test_flagged_and_uncertain(self):
        self.assertEqual(G.interpret(resp(safeSearchAnnotation={**SAFE, "adult": "LIKELY"}))["status"], "flagged")
        self.assertEqual(G.interpret(resp(safeSearchAnnotation={**SAFE, "violence": "POSSIBLE"}))["status"], "uncertain")
        self.assertEqual(G.interpret(resp(safeSearchAnnotation={"adult": "VERY_UNLIKELY"}))["status"], "uncertain")

    def test_errors_raise(self):
        for bad in ({"responses": [{"error": {"message": "x"}}]}, {"responses": [{}]}, {}):
            with self.assertRaises(Exception):
                G.interpret(bad)


class Adapter(unittest.TestCase):
    def test_request_and_fail_closed(self):
        seen = {}

        def opener(req, timeout):
            seen["url"], seen["key"], seen["body"] = req.full_url, req.headers.get("X-goog-api-key"), json.loads(req.data)
            return io.BytesIO(json.dumps(resp(logoAnnotations=[{"description": "Adidas", "score": 0.8}])).encode())
        m = G.GoogleVisionModerator("k", opener)
        self.assertEqual(m.check(b"img")["logos"], ["Adidas"])
        self.assertEqual(seen["key"], "k")
        self.assertNotIn("k", seen["url"])                     # nøglen i header, ikke i URL/logs
        self.assertEqual(len(seen["body"]["requests"][0]["features"]), 3)

        def broken(req, timeout):
            raise TimeoutError()
        with self.assertRaises(TimeoutError):                  # run_moderation gør det til "uncertain" (held)
            G.GoogleVisionModerator("k", broken).check(b"img")
        self.assertIs(G.GoogleVisionModerator.is_mock, False)


if __name__ == "__main__":
    unittest.main()
