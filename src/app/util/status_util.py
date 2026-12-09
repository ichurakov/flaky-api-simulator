from fastapi import status
import random

class StatusUtil:

    @staticmethod
    def get_random_http_status() -> status:
        return random.choice([
            status.HTTP_200_OK,
            status.HTTP_200_OK,
            status.HTTP_200_OK,
            status.HTTP_400_BAD_REQUEST,
            status.HTTP_500_INTERNAL_SERVER_ERROR
        ])
