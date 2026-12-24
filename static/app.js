const resultDisplay = document.querySelector("#result");
const expressionDisplay = document.querySelector("#expression");
const messageDisplay = document.querySelector("#message");

let currentInput = "0";
let storedValue = null;
let pendingOperation = null;
let waitingForInput = false;

const operationSymbols = {
  add: "+",
  subtract: "−",
  multiply: "×",
  divide: "÷",
};

function render() {
  resultDisplay.textContent = currentInput;
  messageDisplay.textContent = "";
}

function enterDigit(digit) {
  if (waitingForInput) {
    currentInput = digit;
    waitingForInput = false;
  } else if (currentInput === "0") {
    currentInput = digit;
  } else if (currentInput === "-0") {
    currentInput = `-${digit}`;
  } else {
    currentInput += digit;
  }
  render();
}

function enterDecimal() {
  if (waitingForInput) {
    currentInput = "0.";
    waitingForInput = false;
  } else if (!currentInput.includes(".")) {
    currentInput += ".";
  }
  render();
}

function chooseOperation(operation) {
  storedValue = Number(currentInput);
  pendingOperation = operation;
  waitingForInput = true;
  expressionDisplay.textContent = `${currentInput} ${operationSymbols[operation]}`;
  render();
}

function clearCalculator() {
  currentInput = "0";
  storedValue = null;
  pendingOperation = null;
  waitingForInput = false;
  expressionDisplay.textContent = "Ready when you are";
  render();
}

function toggleSign() {
  if (currentInput !== "0") {
    currentInput = currentInput.startsWith("-") ? currentInput.slice(1) : `-${currentInput}`;
  }
  render();
}

function backspace() {
  if (waitingForInput) return;
  currentInput = currentInput.length > 1 ? currentInput.slice(0, -1) : "0";
  if (currentInput === "-") currentInput = "0";
  render();
}

async function calculate() {
  if (storedValue === null || pendingOperation === null || waitingForInput) return;

  const firstOperand = storedValue;
  const secondOperand = Number(currentInput);
  const operation = pendingOperation;
  expressionDisplay.textContent =
    `${firstOperand} ${operationSymbols[operation]} ${secondOperand} =`;
  messageDisplay.textContent = "";

  try {
    const response = await fetch("/calc", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ a: firstOperand, b: secondOperand, operation }),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "The calculation could not be completed.");
    }

    currentInput = String(data.result);
    resultDisplay.textContent = currentInput;
    storedValue = null;
    pendingOperation = null;
    waitingForInput = true;
  } catch (error) {
    messageDisplay.textContent = error.message || "Unable to reach the calculator API.";
  }
}

document.querySelector(".keypad").addEventListener("click", (event) => {
  const button = event.target.closest("button");
  if (!button) return;

  if (button.dataset.digit !== undefined) {
    enterDigit(button.dataset.digit);
  } else if (button.dataset.operation) {
    chooseOperation(button.dataset.operation);
  } else if (button.dataset.action === "decimal") {
    enterDecimal();
  } else if (button.dataset.action === "equals") {
    calculate();
  } else if (button.dataset.action === "clear") {
    clearCalculator();
  } else if (button.dataset.action === "sign") {
    toggleSign();
  } else if (button.dataset.action === "backspace") {
    backspace();
  }
});

document.addEventListener("keydown", (event) => {
  if (/^\d$/.test(event.key)) {
    enterDigit(event.key);
  } else if (event.key === ".") {
    enterDecimal();
  } else if (event.key === "Backspace") {
    backspace();
  } else if (event.key === "Escape") {
    clearCalculator();
  } else if (event.key === "Enter" || event.key === "=") {
    calculate();
  } else if (event.key === "+") {
    chooseOperation("add");
  } else if (event.key === "-") {
    chooseOperation("subtract");
  } else if (event.key === "*") {
    chooseOperation("multiply");
  } else if (event.key === "/") {
    event.preventDefault();
    chooseOperation("divide");
  }
});
