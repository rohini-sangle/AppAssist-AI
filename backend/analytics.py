import pandas as pd


def generate_analytics(tickets):

    if not tickets:

        return {
            "total_tickets": 0,
            "applications": {},
            "priorities": {},
            "categories": {}
        }

    df = pd.DataFrame(tickets)

    return {
        "total_tickets": len(df),

        "applications": (
            df["application"]
            .value_counts()
            .to_dict()
        ),

        "priorities": (
            df["priority"]
            .value_counts()
            .to_dict()
        ),

        "categories": (
            df["category"]
            .value_counts()
            .to_dict()
        )
    }