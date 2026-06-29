from fastapi import Request

from pers.services.detector import DetectorService


def get_detector(request: Request) -> DetectorService:
    return request.app.state.detector
