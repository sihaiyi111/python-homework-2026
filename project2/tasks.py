"""Complete the four original visualization tasks. Keep plotting separate from fitting."""
import numpy as np

# Task #1, slides 43–46 — 2D decision regions
def plot_regions(ax, xx, yy, region, X, y):
    # TODO A: contourf for predicted labels, 
    # scatter for measured labels, axis units.
    ax.contourf(
        xx,yy,region,
        levels=[-0.5,0.5,1.5,2.5], #region分段涂色
        colors=["#dbeafe","#dcfce7","#fee2e2"],
        alpha=0.7
    )
    for label,name,color in [
        (0,"setosa","tab:blue"),
        (1,"versicolor","tab:green"),
        (2,"virginica","tab:red"),
    ]:
        points=X[y==label]
        ax.scatter(points[:,0],points[:,1],color=color,label=name)
    ax.set_xlabel("Petal length (cm)")
    ax.set_ylabel("Petal width (cm)")
    ax.legend()


# Task #1, slides 47–49 — probability maps for each classifier
def plot_probabilities(axes, xx, yy, probabilities, class_names):
    # (3,)坐标系 (120,160) (120,160) (120,160,3) (3,)
    # TODO B: one panel per class, same 0..1 levels and
    # meaningful colorbars.
    for i,name in enumerate(class_names):
        ax=axes[i]
        p=probabilities[:,:,i]
        picture=ax.contourf(
            xx,yy,p,
            levels=np.linspace(0,1,11),
            cmap="viridis",#渐变
            vmin=0,
            vmax=1
        )
        #在i个坐标系上画probabilities

        ax.set_title(name)
        ax.set_xlabel("Petal length (cm)")
        ax.set_ylabel("Petal width (cm)")
        ax.figure.colorbar(picture,ax=ax,label="Probability")


# Task #2, slides 50–52 — binary decision plane
def plot_boundary_3d(ax, model, X, y):
    # (100,3) (100,)真实类别
    
    # TODO C: observed points + linear binary 0.5 boundary plane.
    # The supplied binary model is fitted in raw feature units.
    for lable,name,color in [
        (1,"versicolor","tab:blue"),
        (2,"virginica","tab:orange"),
    ]:
        points=X[y==lable] #当前类别的花
        ax.scatter(
            points[:,0],
            points[:,1],
            points[:,2],
            color=color,
            label=name
        )

    w0,w1,w2=model.coef_[0]
    b=model.intercept_[0]
    #取模型的三个权重和截距

    sepal_width=np.linspace(X[:,0].min(),X[:,0].max(),30)
    petal_length=np.linspace(X[:,1].min(),X[:,1].max(),30)
    xx,yy=np.meshgrid(sepal_width,petal_length)
    #s = w₂x₂ + w₃x₃ + w₄x₄ + b
    zz = -(w0 * xx + w1 * yy + b) / w2

    ax.plot_surface(xx, yy, zz, color="gray", alpha=0.3)

    ax.set_xlabel("Sepal width (cm)")  
    ax.set_ylabel("Petal length (cm)")   
    ax.set_zlabel("Petal width (cm)")      
    ax.set_title("Decision plane: P(virginica) = 0.5")  
    ax.legend()# 显示蓝点和橙点对应的品种



# Task #3, slide 53 — probabilities in 3D
def plot_probability_3d(ax, model, X, y):
    # TODO D: sample a 3D grid and show a class probability with a fixed scale.
    # Supplement the volume with slices if helpful. Label all three features.
    s_width=np.linspace(X[:,0].min(),X[:,0].max(),12)
    p_length=np.linspace(X[:,1].min(),X[:,1].max(),12)
    p_width=np.linspace(X[:,2].min(),X[:,2].max(),12)

    xx,yy,zz=np.meshgrid(s_width,p_length,p_width)
    #(12,12,12)
    grid=np.column_stack((xx.ravel(),yy.ravel(),zz.ravel()))
    #(1728,3)

    probabilities=model.predict_proba(grid)
    p_virginica=probabilities[:,1]

    points = ax.scatter(
        grid[:, 0], grid[:, 1], grid[:, 2],
        c=p_virginica,
        cmap="viridis",
        vmin=0,
        vmax=1,
        s=9,
        depthshade=False,
    )

    ax.set_xlabel("Sepal width (cm)")
    ax.set_ylabel("Petal length (cm)")
    ax.set_zlabel("Petal width (cm)")
    ax.set_title("3D probability of virginica")
    ax.figure.colorbar(points, ax=ax, label="P(virginica)")
    

# Task #4, slides 54–57 — optional hook for a saved-state extension
def draw_frame(ax, state, grid, shape, X, y):
    # Optional Task 4 extension: use a saved (W,b) pair, without retraining.
    raise NotImplementedError("Optional TODO: learning animation")
