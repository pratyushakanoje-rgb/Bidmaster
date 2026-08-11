/*====================================
    STAR RATING
====================================*/

const stars = document.querySelectorAll(".rating-stars i");
let selectedRating = 0;

stars.forEach((star, index) => {

    star.addEventListener("mouseover", () => {

        stars.forEach((s, i) => {
            s.classList.toggle("active", i <= index);
        });

    });

    star.addEventListener("mouseleave", () => {

        stars.forEach((s, i) => {
            s.classList.toggle("active", i < selectedRating);
        });

    });

    star.addEventListener("click", () => {

        selectedRating = index + 1;

        stars.forEach((s, i) => {
            s.classList.toggle("active", i < selectedRating);
        });

    });

});


/*====================================
    CHARACTER COUNTER
====================================*/

const textarea = document.querySelector("textarea");
const counter = document.querySelector(".char-count");

if (textarea && counter) {

    textarea.addEventListener("input", () => {

        counter.innerText = `${textarea.value.length} / 500`;

    });

}


/*====================================
    REVIEW TYPE
====================================*/

const reviewType = document.getElementById("reviewType");
const targetLabel = document.getElementById("targetLabel");

if(reviewType){

    reviewType.addEventListener("change",function(){

        if(this.value==="product"){

            targetLabel.innerText="Select Product";

        }

        else if(this.value==="seller"){

            targetLabel.innerText="Select Seller";

        }

        else{

            targetLabel.innerText="Platform";

        }

    });

}


/*====================================
    SUBMIT REVIEW
====================================*/

const form = document.querySelector(".review-form form");

if(form){

    form.addEventListener("submit",function(e){

        e.preventDefault();

        if(selectedRating===0){

            alert("Please select a rating.");
            return;

        }

        const btn = document.querySelector(".submit-review");

        btn.innerHTML = "✔ Review Submitted";

        btn.style.background="#16a34a";

        setTimeout(()=>{

            btn.innerHTML='<i class="fa-solid fa-paper-plane"></i> Submit Review';

            btn.style.background="";

            form.reset();

            counter.innerText="0 / 500";

            selectedRating=0;

            stars.forEach(s=>s.classList.remove("active"));

        },2000);

    });

}


/*====================================
    HELPFUL BUTTON
====================================*/

const helpfulBtns = document.querySelectorAll(".review-footer button");

helpfulBtns.forEach(btn=>{

    btn.addEventListener("click",()=>{

        if(btn.classList.contains("liked")){

            return;

        }

        btn.classList.add("liked");

        let count=parseInt(btn.innerText.match(/\d+/)[0]);

        btn.innerText=`Helpful (${count+1})`;

        btn.style.background="#2563eb";

    });

});


/*====================================
    FILTER BUTTONS
====================================*/

const filterBtns=document.querySelectorAll(".review-filters button");

filterBtns.forEach(button=>{

    button.addEventListener("click",()=>{

        filterBtns.forEach(b=>b.classList.remove("active"));

        button.classList.add("active");

    });

});


/*====================================
    CARD HOVER EFFECT
====================================*/

document.querySelectorAll(".review-card").forEach(card=>{

    card.addEventListener("mouseenter",()=>{

        card.style.transform="translateY(-6px)";

    });

    card.addEventListener("mouseleave",()=>{

        card.style.transform="translateY(0px)";

    });

});


/*====================================
    SMOOTH PAGE LOAD
====================================*/

window.addEventListener("load",()=>{

    document.querySelectorAll(".summary-card,.review-form,.breakdown,.review-card").forEach((el,index)=>{

        el.style.opacity="0";
        el.style.transform="translateY(20px)";

        setTimeout(()=>{

            el.style.transition=".5s ease";
            el.style.opacity="1";
            el.style.transform="translateY(0)";

        },index*100);

    });

});