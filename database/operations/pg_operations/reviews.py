from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from database.models.pg_models.products import ProductReviews, Products
from fastapi.exceptions import HTTPException
from datetime import datetime, timezone
from typing import Optional
from icecream import ic

class ReviewCrud:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add_review(
        self,
        product_id: str,
        user_name: str,
        rating: int,
        comment: str,
        user_email: Optional[str] = None
    ):
        try:
            if rating < 1 or rating > 5:
                raise HTTPException(status_code=400, detail="Rating must be between 1 and 5")
            if not comment.strip():
                raise HTTPException(status_code=400, detail="Review comment cannot be empty")
            if not user_name.strip():
                user_name = "Valued Customer"

            async with self.session.begin():
                # Check product exists
                exists = (await self.session.execute(
                    select(Products.id).where(Products.id == product_id)
                )).scalar_one_or_none()
                if not exists:
                    raise HTTPException(status_code=404, detail="Product not found")

                review = ProductReviews(
                    product_id=product_id,
                    user_name=user_name.strip(),
                    user_email=user_email.strip() if user_email else None,
                    rating=rating,
                    comment=comment.strip(),
                    datetime=datetime.now(timezone.utc)
                )
                self.session.add(review)

            return {"message": "Review submitted successfully"}
        except HTTPException:
            raise
        except Exception as e:
            ic(f"Error submitting review: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to submit review: {e}")

    async def get_reviews(self, product_id: str):
        try:
            stmt = select(
                ProductReviews.id,
                ProductReviews.product_id,
                ProductReviews.user_name,
                ProductReviews.rating,
                ProductReviews.comment,
                ProductReviews.datetime
            ).where(
                ProductReviews.product_id == product_id
            ).order_by(desc(ProductReviews.datetime))

            res = (await self.session.execute(stmt)).mappings().all()
            reviews = [dict(r) for r in res]

            total_count = len(reviews)
            breakdown = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
            total_sum = 0

            for r in reviews:
                star = r.get("rating", 5)
                if star in breakdown:
                    breakdown[star] += 1
                total_sum += star

            avg = round(total_sum / total_count, 1) if total_count > 0 else 5.0

            return {
                "reviews": reviews,
                "total_reviews": total_count,
                "average_rating": avg,
                "breakdown": breakdown
            }
        except Exception as e:
            ic(f"Error fetching reviews: {e}")
            return {
                "reviews": [],
                "total_reviews": 0,
                "average_rating": 5.0,
                "breakdown": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
            }
