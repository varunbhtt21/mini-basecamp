import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { Todo, CreateTodoData } from "@/types";
import { toast } from "sonner";

export function useTodos(listId: number, isCompleted?: boolean) {
  return useQuery({
    queryKey: ["todos", listId, isCompleted],
    queryFn: async () => {
      const params = isCompleted !== undefined ? { is_completed: isCompleted } : {};
      const { data } = await api.get<Todo[]>(`/todo-lists/${listId}/todos`, { params });
      return data;
    },
    enabled: !!listId,
  });
}

export function useCreateTodo(listId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (todoData: CreateTodoData) => {
      const { data } = await api.post<Todo>(`/todo-lists/${listId}/todos`, todoData);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["todos", listId] });
      queryClient.invalidateQueries({ queryKey: ["todoLists", listId] });
      toast.success("Todo created");
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || "Failed to create todo");
    },
  });
}

export function useUpdateTodo(todoId: number, listId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (updates: Partial<CreateTodoData>) => {
      const { data } = await api.patch<Todo>(`/todos/${todoId}`, updates);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["todos", listId] });
      queryClient.invalidateQueries({ queryKey: ["todoLists", listId] });
      toast.success("Todo updated");
    },
  });
}

export function useToggleTodo(todoId: number, listId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (isCompleted: boolean) => {
      const endpoint = isCompleted ? "complete" : "uncomplete";
      const { data } = await api.patch<Todo>(`/todos/${todoId}/${endpoint}`);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["todos", listId] });
      queryClient.invalidateQueries({ queryKey: ["todoLists", listId] });
    },
  });
}

export function useDeleteTodo(todoId: number, listId: number) {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async () => {
      await api.delete(`/todos/${todoId}`);
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["todos", listId] });
      queryClient.invalidateQueries({ queryKey: ["todoLists", listId] });
      toast.success("Todo deleted");
    },
  });
}
