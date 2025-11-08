import { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useTodoList } from "@/hooks/useTodoLists";
import { useTodos, useToggleTodo } from "@/hooks/useTodos";
import { useAuth } from "@/contexts/AuthContext";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Badge } from "@/components/ui/badge";
import { ArrowLeft, LogOut } from "lucide-react";
import { CreateTodoDialog } from "@/components/todos/CreateTodoDialog";
import { format, isPast } from "date-fns";
import { toast } from "sonner";

export default function TodoListDetail() {
  const { projectId, listId } = useParams<{ projectId: string; listId: string }>();
  const navigate = useNavigate();
  const todoListId = Number(listId);
  const [showCompleted, setShowCompleted] = useState(true);
  const { logout } = useAuth();

  const { data: todoList, isLoading: listLoading } = useTodoList(todoListId);
  const { data: todos, isLoading: todosLoading } = useTodos(todoListId, showCompleted ? undefined : false);

  const filteredTodos = todos || [];

  const handleLogout = async () => {
    try {
      await logout();
      toast.success("Signed out successfully");
      navigate("/login");
    } catch (error) {
      toast.error("Failed to sign out");
    }
  };

  if (listLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      </div>
    );
  }

  if (!todoList) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold mb-2">Todo list not found</h2>
          <Button onClick={() => navigate(`/projects/${projectId}`)}>
            Go back to project
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen">
      <div className="container mx-auto px-4 py-8 max-w-4xl">
        <div className="flex items-center justify-between mb-6">
          <Button
            variant="ghost"
            onClick={() => navigate(`/projects/${projectId}`)}
            className="glass-subtle hover:glass transition-all"
          >
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Project
          </Button>
          <Button
            variant="outline"
            onClick={handleLogout}
            className="glass-subtle hover:glass transition-all duration-300 hover:scale-105 button-press group font-semibold"
          >
            <LogOut className="mr-2 h-4 w-4 group-hover:rotate-12 transition-transform duration-300" />
            <span>Sign Out</span>
          </Button>
        </div>

        {/* Todo List Header */}
        <div className="glass-strong rounded-2xl p-8 shadow-2xl mb-8">
          <h1 className="text-4xl font-bold tracking-tight mb-2">{todoList.name}</h1>
          {todoList.description && (
            <p className="text-lg text-muted-foreground">{todoList.description}</p>
          )}
        </div>

        {/* Controls */}
        <div className="glass rounded-2xl p-6 shadow-xl mb-6">
          <div className="flex items-center justify-between">
            <Button
              variant={showCompleted ? "secondary" : "outline"}
              size="sm"
              onClick={() => setShowCompleted(!showCompleted)}
              className={showCompleted ? "glass-subtle" : ""}
            >
              {showCompleted ? "Hide" : "Show"} Completed
            </Button>
            <CreateTodoDialog listId={todoListId} />
          </div>
        </div>

        {todosLoading ? (
          <div className="flex justify-center py-12">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-primary border-t-transparent" />
          </div>
        ) : filteredTodos.length > 0 ? (
          <div className="space-y-3">
            {filteredTodos.map((todo) => (
              <TodoItem key={todo.id} todo={todo} listId={todoListId} />
            ))}
          </div>
        ) : (
          <div className="flex flex-col items-center justify-center py-20">
            <div className="glass-strong rounded-2xl p-12 text-center shadow-xl max-w-md">
              <h3 className="text-2xl font-bold mb-3">No todos yet</h3>
              <p className="text-muted-foreground mb-8 text-lg">
                Add your first todo to get started
              </p>
              <CreateTodoDialog listId={todoListId} />
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function TodoItem({ todo, listId }: { todo: any; listId: number }) {
  const toggleTodo = useToggleTodo(todo.id, listId);
  const isOverdue = todo.due_date && !todo.is_completed && isPast(new Date(todo.due_date));

  return (
    <div className="flex items-start gap-4 rounded-xl glass glass-hover p-5 shadow-md transition-all">
      <Checkbox
        checked={todo.is_completed}
        onCheckedChange={() => toggleTodo.mutate(!todo.is_completed)}
        className="mt-1"
      />
      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-2">
          <h3
            className={`font-semibold text-lg ${
              todo.is_completed ? "line-through text-muted-foreground" : ""
            }`}
          >
            {todo.title}
          </h3>
          {isOverdue && <Badge variant="destructive" className="shadow-sm">Overdue</Badge>}
        </div>
        {todo.description && (
          <p className="text-sm text-muted-foreground mt-2">{todo.description}</p>
        )}
        <div className="flex items-center gap-4 mt-3 text-sm">
          {todo.due_date && (
            <span className="glass-subtle rounded-full px-3 py-1 text-muted-foreground font-medium">
              Due: {format(new Date(todo.due_date), "MMM d, yyyy")}
            </span>
          )}
          {todo.assignees && todo.assignees.length > 0 && (
            <span className="glass-subtle rounded-full px-3 py-1 text-muted-foreground font-medium">
              {todo.assignees.length} assignees
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
