import java.util.ArrayList;
import java.util.List;
import java.util.Scanner;

public class TodoApp {

    // 1. Custom class to hold task state (description + completion status)
    static class Task {
        String description;
        boolean isCompleted;

        Task(String description) {
            this.description = description;
            this.isCompleted = false;
        }

        @Override
        public String toString() {
            String status = isCompleted ? "[✓]" : "[ ]";
            return status + " " + description;
        }
    }

    private static final List<Task> todoList = new ArrayList<>();
    private static final Scanner scanner = new Scanner(System.in);

    public static void main(String[] args) {
        System.out.println("=== Welcome to Your Java To-Do List App ===");

        // 2. Modern switch expression and try-with-resources for safe Scanner closing
        try (scanner) {
            boolean running = true;
            while (running) {
                printMenu();
                int choice = getValidInt("Choose an option (1-5): ");

                switch (choice) {
                    case 1 -> viewTasks();
                    case 2 -> addTask();
                    case 3 -> markTaskCompleted();
                    case 4 -> removeTask();
                    case 5 -> {
                        running = false;
                        System.out.println("\nGoodbye! Have a productive day.");
                    }
                    default -> System.out.println("Invalid option. Please choose between 1 and 5.");
                }
            }
        }
    }

    private static void printMenu() {
        System.out.println("\n--- Options ---");
        System.out.println("1. View Tasks");
        System.out.println("2. Add Task");
        System.out.println("3. Mark Task as Completed");
        System.out.println("4. Remove Task");
        System.out.println("5. Exit");
    }

    // 3. Reusable helper method to prevent InputMismatchException crashes
    private static int getValidInt(String prompt) {
        while (true) {
            System.out.print(prompt);
            String input = scanner.nextLine().trim();
            try {
                return Integer.parseInt(input);
            } catch (NumberFormatException e) {
                System.out.println("Invalid input! Please enter a valid number.");
            }
        }
    }

    private static void viewTasks() {
        System.out.println("\n--- Your Tasks ---");
        if (todoList.isEmpty()) {
            System.out.println("Your list is empty!");
            return;
        }
        for (int i = 0; i < todoList.size(); i++) {
            System.out.println((i + 1) + ". " + todoList.get(i));
        }
    }

    private static void addTask() {
        System.out.print("\nEnter the task description: ");
        String description = scanner.nextLine().trim();
        
        // 4. Prevent adding blank tasks
        if (description.isEmpty()) {
            System.out.println("Task description cannot be empty!");
            return;
        }
        todoList.add(new Task(description));
        System.out.println("Task added successfully!");
    }

    // 5. Meaningful new feature: Mark tasks done instead of just deleting them
    private static void markTaskCompleted() {
        if (todoList.isEmpty()) {
            System.out.println("\nNo tasks available to complete!");
            return;
        }
        viewTasks();
        int taskNum = getValidInt("Enter the task number to mark as completed: ");
        if (isValidTaskIndex(taskNum)) {
            Task task = todoList.get(taskNum - 1);
            task.isCompleted = true;
            System.out.println("Marked '" + task.description + "' as completed!");
        } else {
            System.out.println("Invalid task number.");
        }
    }

    private static void removeTask() {
        if (todoList.isEmpty()) {
            System.out.println("\nNothing to remove!");
            return;
        }
        viewTasks();
        int taskNum = getValidInt("Enter the task number to remove: ");
        if (isValidTaskIndex(taskNum)) {
            Task removed = todoList.remove(taskNum - 1);
            System.out.println("Removed: " + removed.description);
        } else {
            System.out.println("Invalid task number.");
        }
    }

    private static boolean isValidTaskIndex(int taskNum) {
        return taskNum > 0 && taskNum <= todoList.size();
    }
}
