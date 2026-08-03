new Chart(
document.getElementById("contractChart"),
{
type:"doughnut",

data:{
labels:[
"Month-to-Month",
"One Year",
"Two Year"
],

datasets:[{

data:[
3875,
1472,
1685
]

}]

}

}

);

new Chart(

document.getElementById("paymentChart"),

{

type:"bar",

data:{

labels:[

"Electronic Check",

"Mailed Check",

"Bank Transfer",

"Credit Card"

],

datasets:[{

label:"Revenue",

data:[42,27,20,18]

}]

}

}

);