from fastapi import FastAPI, Request
from pydantic import BaseModel
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from db.database import get_db

app = FastAPI()
templates = Jinja2Templates(directory="templates")


#pydantic model for tasks
class Task(BaseModel):
    title: str
    desc : str | None = None
    done : bool = False

tasks = {}
task_id_counter = 1
@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "title": "To-Do List"})

@app.get("/tasks",response_class=HTMLResponse)
def get_tasks(request: Request):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tasks")
    tasks = cursor.fetchall()
    cursor.close()
    conn.close()
    return templates.TemplateResponse("tasks.html", {"request": request, "tasks": tasks})


@app.post("/tasks")
def create_task(task:Task):
    conn = get_db()
    cursor = conn.cursor()
    query = "INSERT INTO tasks (title, `desc`, done) values (%s, %s, %s)"
    values = (task.title,task.desc, task.done)
    cursor.execute(query,values)
    conn.commit()
    cursor.close()
    conn.close()
    return {
        "message": "Task created successfully!",
        "task": {
            "title": task.title,
            "desc": task.desc,
            "done": task.done
        }
    }
  
   
@app.get("/tasks/{task_title}", response_class=HTMLResponse)
def get_task(request: Request, task_title: str):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    query=" SELECT * FROM tasks where title LIKE %s"
    value = task_title
    cursor.execute(query, (value,))
    task = cursor.fetchone() 
    cursor.close()
    conn.close()
    if task:
        return templates.TemplateResponse(
            "tasks.html",
            {"request": request, "tasks": [task]}  
        )
    return templates.TemplateResponse(
        "tasks.html",
        {"request": request, "tasks": []}  # empty list, table shows nothing
    )
   
@app.put("/tasks/{task_title}")
def update_task(task_title: str):
    conn = get_db()
    cursor = conn.cursor()
    query = "UPDATE tasks set done = %s WHERE title = %s"
    cursor.execute(query, (False,task_title ))
    conn.commit()
    updated_rows = cursor.rowcount
    cursor.close()
    conn.close()
    if updated_rows == 0:
        return {"message": "Task not found"}
    return {"message": "Task Updated Successfully !!"}

@app.delete("/tasks/{task_title}")
def delete_task(task_title:str):
    conn = get_db()
    cursor = conn.cursor()
    query = "DELETE from tasks WHERE title = %s"
    cursor.execute(query, (task_title,))
    conn.commit()
    deleted_rows = cursor.rowcount   # how many rows were deleted
    cursor.close()
    conn.close()
    
    if deleted_rows == 0:
        return {"message": "Task not found"}
    return {"message": "Task deleted successfully!"}
    

    


   
         


