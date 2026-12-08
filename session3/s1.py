
from fastapi import FastAPI, Body
from pydantic import BaseModel, Field, ConfigDict, ValidationError
from typing import Annotated
from pydantic import StringConstraints

app = FastAPI()


# ==================================================
# PART A: SCHEMA CONTRACTS AND PYDANTIC FUNDAMENTALS
# ==================================================


# 1. Normal Python type hints

def add(a: int, b: int) -> int:
    return a + b


# 2. Normal Python class without validation

class NormalPost:
    def __init__(self, title, content):
        self.title = title
        self.content = content


# 3. Inheritance

class Animal:
    def speak(self):
        return "Animal speaking"


class Dog(Animal):
    pass


# 4. Basic Pydantic model

class BasicPost(BaseModel):
    title: str
    content: str


# 5. Receiving a raw dictionary without field validation

@app.post("/rawposts")
def create_raw_post(payload: dict = Body(...)):
    return payload


# 6. Receiving a validated Pydantic model

@app.post("/basicposts")
def create_basic_post(post: BasicPost):
    return {
        "title": post.title,
        "content": post.content
    }


# ==================================================
# PART B: FIELDS, DEFAULTS AND VALIDATION
# ==================================================


# 7. Required, default and nullable fields

class Post(BaseModel):

    # Reject unexpected fields
    model_config = ConfigDict(extra="forbid")

    # Required fields with length constraints
    title: str = Field(min_length=1, max_length=100)
    content: str = Field(min_length=1, max_length=2000)

    # Optional field with a default value
    published: bool = True

    # Optional and nullable field with constraints
    rating: int | None = Field(
        default=None,
        ge=1,
        le=5
    )


# 8. Required and nullable combinations

class RequiredFields(BaseModel):
    a: int
    b: int = 5
    c: int | None
    d: int | None = None


@app.post("/required-fields")
def check_required_fields(data: RequiredFields):
    return data


# 9. Default type coercion

class CoercionExample(BaseModel):
    price: float
    stock: int
    available: bool


@app.post("/coercion")
def check_coercion(data: CoercionExample):
    return {
        "data": data.model_dump(),
        "price_type": type(data.price).__name__,
        "stock_type": type(data.stock).__name__,
        "available_type": type(data.available).__name__
    }


# 10. Strict field validation

class StrictExample(BaseModel):
    stock: int = Field(strict=True)


@app.post("/strict")
def check_strict_validation(data: StrictExample):
    return data


# 11. Strict validation for an entire model

class StrictModel(BaseModel):
    model_config = ConfigDict(strict=True)

    name: str
    price: float
    stock: int


@app.post("/strict-model")
def check_strict_model(data: StrictModel):
    return data


# 12. Numerical constraints and default validation

class Inventory(BaseModel):
    price: float = Field(gt=0)
    stock: int = Field(
        default=0,
        ge=0,
        validate_default=True
    )
    discount: float = Field(
        default=0,
        ge=0,
        le=100
    )


@app.post("/inventory")
def check_inventory(data: Inventory):
    return data


# 13. Removing whitespace and rejecting blank strings

class NonBlankPost(BaseModel):
    title: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1
        )
    ]


@app.post("/nonblank")
def check_nonblank(data: NonBlankPost):
    return data


# ==================================================
# PART C: MODEL INSTANCES AND SERIALIZATION
# ==================================================


# 14. Returning a Pydantic model directly

@app.post("/createposts")
def create_post(post: Post):
    return post


# 15. Converting a model into a dictionary

@app.post("/dictionary")
def convert_to_dictionary(post: Post):
    post_dict = post.model_dump()
    return post_dict


# 16. Serialization methods

@app.post("/serialization")
def serialize_post(post: Post):

    return {
        "normal": post.model_dump(),

        "include": post.model_dump(
            include={"title", "rating"}
        ),

        "exclude": post.model_dump(
            exclude={"rating"}
        ),

        "exclude_none": post.model_dump(
            exclude_none=True
        ),

        "exclude_unset": post.model_dump(
            exclude_unset=True
        ),

        "exclude_defaults": post.model_dump(
            exclude_defaults=True
        ),

        "json_compatible_dict": post.model_dump(
            mode="json"
        ),

        "json_string": post.model_dump_json()
    }


# 17. Dictionary unpacking and adding new fields

@app.post("/unpacking")
def unpack_post(post: Post):

    new_post = {
        **post.model_dump(),
        "id": 1
    }

    return new_post


# 18. Returning a JSON string (demonstration of a mistake)

@app.post("/double-encoding")
def double_encoding(post: Post):
    return post.model_dump_json()


# 19. Root endpoint

@app.get("/")
def root():
    return {"message": "Section 03 - Pydantic Validation"}


# ==================================================
# STANDALONE PYTHON DEMONSTRATIONS
# Run using: python main.py
# ==================================================


def run_demonstrations():

    print("\n--- Normal Python Type Hints ---")

    print(add(10, 20))
    print(add("Hello", "World"))


    print("\n--- Normal Python Class ---")

    normal_post = NormalPost(123, False)

    print(normal_post.title)
    print(normal_post.content)


    print("\n--- Inheritance ---")

    dog = Dog()
    print(dog.speak())


    print("\n--- Pydantic Model Instance ---")

    post = Post(
        title="Python",
        content="Learning FastAPI"
    )

    print(post)
    print(type(post))
    print(post.title)
    print(post.content)
    print(post.published)
    print(post.rating)


    print("\n--- Validation Error ---")

    try:
        invalid_post = Post(
            title=123,
            content="Learning FastAPI"
        )

    except ValidationError as error:
        print(error)


    print("\n--- Model to Dictionary ---")

    post_dict = post.model_dump()

    print(post_dict)
    print(type(post_dict))


    print("\n--- Modifying Dictionary ---")

    post_dict["title"] = "Java"

    print(post.title)
    print(post_dict["title"])


    print("\n--- Model to JSON String ---")

    json_data = post.model_dump_json()

    print(json_data)
    print(type(json_data))


    print("\n--- Serialization Options ---")

    print(post.model_dump())
    print(post.model_dump(exclude_none=True))
    print(post.model_dump(exclude_unset=True))
    print(post.model_dump(exclude_defaults=True))


    print("\n--- Explicitly Supplied Defaults ---")

    post2 = Post(
        title="Python",
        content="Learning FastAPI",
        published=True,
        rating=None
    )

    print(post2.model_dump(exclude_unset=True))
    print(post2.model_dump(exclude_defaults=True))


    print("\n--- Dictionary Unpacking ---")

    new_post = {
        **post.model_dump(),
        "id": 1
    }

    print(new_post)


    print("\n--- Overriding Dictionary Values ---")

    updated_post = {
        **post.model_dump(),
        "title": "Updated Title"
    }

    print(updated_post)
    print(post.title)


    print("\n--- Dictionary to Pydantic Model ---")

    data = {
        "title": "FastAPI",
        "content": "Backend Development"
    }

    post3 = Post(**data)

    print(post3)


    print("\n--- Explicit Model Validation ---")

    post4 = Post.model_validate(data)

    print(post4)


    print("\n--- Generating JSON Schema ---")

    print(Post.model_json_schema())


if __name__ == "__main__":
    run_demonstrations()
